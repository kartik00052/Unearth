"""Deterministic profiling for read-only PostgreSQL sources and uploaded CSVs."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import duckdb
from presidio_analyzer import AnalyzerEngine
from sqlalchemy import Engine, inspect, select, text
from sqlalchemy.engine import Inspector
from sqlalchemy.orm import Session
from sqlalchemy.sql import quoted_name

from app.core.errors import FileRejectedError, SourceUnreachableError
from app.db.models import Profile, SchemaSnapshot
from app.schemas import ColumnProfile, ProfileResponse, RelationshipSuggestion

_analyzer: AnalyzerEngine | None = None

MAX_SAMPLE_VALUES = 5
MAX_OVERLAP_VALUES = 1000
MAX_CSV_BYTES = 25 * 1024 * 1024

PII_ENTITIES = {
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "CREDIT_CARD",
    "US_SSN",
    "IBAN_CODE",
    "IP_ADDRESS",
    "PERSON",
    "DATE_TIME",
    "NRP",
    "MEDICAL_LICENSE",
    "US_BANK_NUMBER",
    "CRYPTO",
    "URL",
}


def get_analyzer() -> AnalyzerEngine:
    global _analyzer
    if _analyzer is None:
        _analyzer = AnalyzerEngine()
    return _analyzer


def detect_pii(column_name: str, values: list[str]) -> list[str]:
    """Return Presidio entity types found in column name or top values."""
    findings: set[str] = set()
    analyzer = get_analyzer()
    probes = [column_name.replace("_", " "), *[v for v in values if isinstance(v, str)][:MAX_SAMPLE_VALUES]]
    for probe in probes:
        if not probe.strip():
            continue
        for result in analyzer.analyze(text=probe, language="en"):
            if result.score >= 0.6 and result.entity_type in PII_ENTITIES:
                findings.add(result.entity_type)
    return sorted(findings)


def mask_value(value: str) -> str:
    if len(value) <= 2:
        return "***"
    return value[0] + "***" + value[-1]


def schema_snapshot_from_engine(engine: Engine) -> dict[str, dict[str, str]]:
    try:
        inspector: Inspector = inspect(engine)
        snapshot: dict[str, dict[str, str]] = {}
        for table in sorted(inspector.get_table_names(schema="public")):
            cols = inspector.get_columns(table, schema="public")
            snapshot[table] = {str(col["name"]): str(col["type"]) for col in cols}
        return snapshot
    except Exception as exc:
        raise SourceUnreachableError("Could not introspect the source database") from exc


def _quote_identifier(engine: Engine, identifier: str) -> str:
    """Quote a catalog-derived identifier using the engine's dialect."""
    return str(engine.dialect.identifier_preparer.quote(quoted_name(identifier, True)))


def _to_str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def profile_postgres_table(engine: Engine, table: str, columns: dict[str, str]) -> list[ColumnProfile]:
    q_table = _quote_identifier(engine, table)
    profiles: list[ColumnProfile] = []
    with engine.connect() as conn:
        conn.execute(text("SET LOCAL statement_timeout = '2000ms'"))
        total = int(conn.execute(text(f"SELECT count(*) FROM {q_table}")).scalar_one())
        for column, data_type in columns.items():
            q_col = _quote_identifier(engine, column)
            row = conn.execute(
                text(
                    f"SELECT count({q_col}), count(DISTINCT {q_col}), "
                    f"min({q_col}::text), max({q_col}::text) FROM {q_table}"
                )
            ).one()
            non_null, distinct, min_v, max_v = int(row[0]), int(row[1]), _to_str(row[2]), _to_str(row[3])
            top_rows = conn.execute(
                text(
                    f"SELECT {q_col}::text, count(*) AS n FROM {q_table} "
                    f"WHERE {q_col} IS NOT NULL GROUP BY 1 ORDER BY n DESC, 1 LIMIT :lim"
                ),
                {"lim": MAX_SAMPLE_VALUES},
            ).all()
            top_raw = [_to_str(r[0]) or "" for r in top_rows]
            pii = detect_pii(column, top_raw)
            top_values = [mask_value(v) for v in top_raw] if pii else top_raw
            lower = data_type.lower()
            numeric = any(k in lower for k in ("int", "numeric", "decimal", "float", "real", "double"))
            histogram = [int(r[1]) for r in top_rows] if not numeric else []
            if numeric and min_v is not None and max_v is not None:
                try:
                    lo, hi = float(min_v), float(max_v)
                    if hi > lo:
                        buckets = []
                        for i in range(5):
                            low_bound = lo + (hi - lo) * i / 5
                            high_bound = lo + (hi - lo) * (i + 1) / 5
                            bucket = conn.execute(
                                text(
                                    f"SELECT count(*) FROM {q_table} WHERE {q_col} >= :lo "
                                    f"AND {q_col} < :hi"
                                ),
                                {"lo": low_bound, "hi": high_bound},
                            ).scalar_one()
                            buckets.append(int(bucket))
                        histogram = buckets
                except ValueError:
                    histogram = []
            profiles.append(
                ColumnProfile(
                    table_name=table,
                    column_name=column,
                    data_type=data_type,
                    count=total,
                    null_count=total - non_null,
                    null_rate=round((total - non_null) / total, 4) if total else 0.0,
                    distinct_count=distinct,
                    min_value=min_v,
                    max_value=max_v,
                    top_values=top_values,
                    histogram=histogram,
                    pii_types=pii,
                )
            )
    return profiles


def discover_relationships(
    engine: Engine, snapshot: dict[str, dict[str, str]], profiles: list[ColumnProfile]
) -> list[RelationshipSuggestion]:
    """Inclusion-dependency suggestions via bounded distinct value overlap."""
    by_key = {(p.table_name, p.column_name): p for p in profiles}
    value_sets: dict[tuple[str, str], set[str]] = {}
    for table, cols in snapshot.items():
        q_table = _quote_identifier(engine, table)
        for column in cols:
            p = by_key.get((table, column))
            if p is None or p.distinct_count == 0 or p.null_count > 0:
                continue
            lower = p.data_type.lower()
            if not ("id" in column.lower() or any(k in lower for k in ("int", "char", "varchar"))):
                continue
            q_col = _quote_identifier(engine, column)
            with engine.connect() as conn:
                rows = conn.execute(
                    text(
                        f"SELECT DISTINCT {q_col}::text FROM {q_table} "
                        f"WHERE {q_col} IS NOT NULL LIMIT :lim"
                    ),
                    {"lim": MAX_OVERLAP_VALUES},
                ).all()
            value_sets[(table, column)] = {str(r[0]) for r in rows}

    suggestions: list[RelationshipSuggestion] = []
    for (src_table, src_col), src_vals in value_sets.items():
        if not src_col.lower().endswith("_id") and "id" not in src_col.lower():
            continue
        for (tgt_table, tgt_col), tgt_vals in value_sets.items():
            if src_table == tgt_table or src_col == tgt_col or not tgt_vals or len(tgt_vals) > len(src_vals):
                continue
            contained = len(tgt_vals & src_vals)
            ratio = contained / len(tgt_vals)
            if ratio < 0.8 or contained == 0:
                continue
            suggestions.append(
                RelationshipSuggestion(
                    from_table=src_table,
                    from_column=src_col,
                    to_table=tgt_table,
                    to_column=tgt_col,
                    overlap_ratio=round(ratio, 4),
                    evidence=f"{contained}/{len(tgt_vals)} distinct values of "
                    f"{tgt_table}.{tgt_col} appear in {src_table}.{src_col}",
                )
            )
    return suggestions[:20]


def profile_csv_file(path: Path, table_name: str) -> tuple[dict[str, dict[str, str]], list[ColumnProfile]]:
    """Profile a CSV file in isolated DuckDB without loading the whole file into Python."""
    if not path.is_file() or path.stat().st_size > MAX_CSV_BYTES:
        raise FileRejectedError("CSV file is missing or exceeds the 25 MB limit")
    try:
        con = duckdb.connect(database=":memory:")
        q_path = path.as_posix().replace("'", "''")
        con.execute(
            f"CREATE VIEW csv_data AS SELECT * FROM read_csv_auto('{q_path}', sample_size=-1, "
            "header=true, all_varchar=true, ignore_errors=true)"
        )
        described = con.execute("DESCRIBE csv_data").fetchall()
        columns = {str(row[0]): "VARCHAR" for row in described}
        con.execute("SET max_execution_time = 2000")
        count_row = con.execute("SELECT count(*) FROM csv_data").fetchone()
        if count_row is None:
            raise FileRejectedError("CSV file is empty or unreadable")
        total = int(count_row[0])
        profiles: list[ColumnProfile] = []
        for column in columns:
            q_col = '"' + column.replace('"', '""') + '"'
            row = con.execute(
                f"SELECT count({q_col}), count(DISTINCT {q_col}), min({q_col}), max({q_col}) FROM csv_data"
            ).fetchone()
            if row is None:
                continue
            non_null, distinct, min_v, max_v = int(row[0]), int(row[1]), row[2], row[3]
            top_rows = con.execute(
                f"SELECT {q_col}, count(*) AS n FROM csv_data WHERE {q_col} IS NOT NULL "
                "GROUP BY 1 ORDER BY n DESC, 1 LIMIT 5"
            ).fetchall()
            top_raw = [str(r[0]) for r in top_rows]
            pii = detect_pii(column, top_raw)
            top_values = [mask_value(v) for v in top_raw] if pii else top_raw
            profiles.append(
                ColumnProfile(
                    table_name=table_name,
                    column_name=column,
                    data_type="VARCHAR",
                    count=total,
                    null_count=total - non_null,
                    null_rate=round((total - non_null) / total, 4) if total else 0.0,
                    distinct_count=distinct,
                    min_value=None if min_v is None else str(min_v),
                    max_value=None if max_v is None else str(max_v),
                    top_values=top_values,
                    histogram=[int(r[1]) for r in top_rows],
                    pii_types=pii,
                )
            )
        con.close()
        return {table_name: columns}, profiles
    except FileRejectedError:
        raise
    except Exception as exc:
        raise FileRejectedError("Could not parse CSV file") from exc


def persist_profile(
    session: Session,
    tenant_id: str,
    source_id: str,
    snapshot: dict[str, dict[str, str]],
    columns: list[ColumnProfile],
    relationships: list[RelationshipSuggestion],
) -> ProfileResponse:
    profile_id = str(uuid4())
    now = datetime.now(UTC)
    profile = Profile(
        id=profile_id,
        tenant_id=tenant_id,
        source_id=source_id,
        profile_json={
            "tables": sorted(snapshot.keys()),
            "columns": [c.model_dump() for c in columns],
            "relationships": [r.model_dump() for r in relationships],
        },
        created_at=now,
    )
    snap = SchemaSnapshot(
        id=str(uuid4()),
        tenant_id=tenant_id,
        source_id=source_id,
        snapshot_json=snapshot,
        created_at=now,
    )
    session.add_all([profile, snap])
    session.commit()
    return ProfileResponse(
        id=profile_id,
        source_id=source_id,
        tables=sorted(snapshot.keys()),
        columns=columns,
        relationships=relationships,
        created_at=now,
    )


def latest_profile(session: Session, tenant_id: str, source_id: str) -> ProfileResponse | None:
    row = session.execute(
        select(Profile)
        .where(Profile.tenant_id == tenant_id, Profile.source_id == source_id)
        .order_by(Profile.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()
    if row is None:
        return None
    data: dict[str, Any] = row.profile_json
    return ProfileResponse(
        id=row.id,
        source_id=row.source_id,
        tables=data.get("tables", []),
        columns=[ColumnProfile.model_validate(c) for c in data.get("columns", [])],
        relationships=[RelationshipSuggestion.model_validate(r) for r in data.get("relationships", [])],
        created_at=row.created_at,
    )


def profile_source(
    engine: Engine,
) -> tuple[dict[str, dict[str, str]], list[ColumnProfile], list[RelationshipSuggestion]]:
    snapshot = schema_snapshot_from_engine(engine)
    columns: list[ColumnProfile] = []
    for table, cols in snapshot.items():
        columns.extend(profile_postgres_table(engine, table, cols))
    return snapshot, columns, discover_relationships(engine, snapshot, columns)
