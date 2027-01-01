"""Deterministic SQL enforcement: catalog allow-list, policy, EXPLAIN, read-only role."""

from pathlib import Path
from typing import Any

import duckdb
import sqlglot
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlglot import exp

from app.core.config import get_settings
from app.core.errors import PermissionDeniedError, ToolUnsafeError, UnsafeSQLError
from app.db.models import Contract, PolicyDecision, SchemaSnapshot, Source, Tool
from app.db.session import read_only_engine
from app.schemas import ToolExecuteResponse
from app.services.compiler import build_select_sql, validate_sql
from app.services.policy import effective_effect

FORBIDDEN_PARAMS = {"__limit"}


def _bound_param_name(column: str) -> str:
    return "p_" + "".join(ch if ch.isalnum() else "_" for ch in column)


def execute_tool(
    session: Session,
    tenant_id: str,
    tool_id: str,
    params: dict[str, Any],
    role: str,
) -> ToolExecuteResponse:
    tool = session.execute(
        select(Tool).where(Tool.tenant_id == tenant_id, Tool.id == tool_id)
    ).scalar_one_or_none()
    if tool is None:
        raise ToolUnsafeError("Tool not found")
    if tool.status != "approved":
        raise ToolUnsafeError("Tool is paused because the source data changed; re-approve before use")

    raw_limit = params.get("limit", 100)
    if isinstance(raw_limit, bool) or not isinstance(raw_limit, int) or raw_limit < 1:
        raise UnsafeSQLError("limit must be a positive integer")
    limit = min(raw_limit, get_settings().max_rows)

    source = session.execute(
        select(Source).where(Source.tenant_id == tenant_id, Source.id == tool.source_id)
    ).scalar_one_or_none()
    if source is None:
        raise ToolUnsafeError("Source not found")
    dialect = "duckdb" if source.kind == "csv" else "postgres"

    snapshot = session.execute(
        select(SchemaSnapshot)
        .where(SchemaSnapshot.tenant_id == tenant_id, SchemaSnapshot.source_id == tool.source_id)
        .order_by(SchemaSnapshot.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()
    table = tool.table_name or ""
    if snapshot is None or table not in snapshot.snapshot_json:
        raise ToolUnsafeError("Tool table is no longer present in the approved schema snapshot")
    catalog_columns = set(snapshot.snapshot_json[table].keys())
    approved_columns = [c for c in tool.allowed_columns_jsonb if c in catalog_columns]
    if not approved_columns:
        raise ToolUnsafeError("No approved columns remain in the current schema")

    decisions = list(
        session.execute(
            select(PolicyDecision).where(PolicyDecision.tenant_id == tenant_id)
        ).scalars().all()
    )
    select_exprs: list[exp.Expression] = []
    masked_columns: list[str] = []
    policy_refs: list[str] = []
    for column in approved_columns:
        effect = effective_effect(decisions, role, table, column)
        if effect == "deny":
            continue
        if effect == "mask":
            select_exprs.append(exp.Alias(this=exp.Literal.string("***"), alias=exp.to_identifier(column, quoted=True)))
            masked_columns.append(column)
        else:
            select_exprs.append(exp.column(column, quoted=True))
        policy_refs.append(f"{role}:{table}.{column}:{effect}")
    if not select_exprs:
        raise PermissionDeniedError("No columns are permitted for this role")

    where: exp.Expression | None = None
    bound: dict[str, Any] = {}
    key_column = tool.key_column or ""
    if "key" in params and params["key"] is not None:
        key = params["key"]
        if isinstance(key, bool) or not isinstance(key, (str, int)):
            raise UnsafeSQLError("key must be a string or integer")
        pname = _bound_param_name(key_column)
        if key_column not in catalog_columns:
            raise ToolUnsafeError("Key column is no longer present in the schema")
        where = exp.EQ(
            this=exp.column(key_column, quoted=True),
            expression=exp.Placeholder(this=pname),
        )
        bound[pname] = key

    sql = build_select_sql(table, select_exprs, where, limit, dialect=dialect)
    allowed_tables = set(snapshot.snapshot_json.keys())
    allowed_cols = set(approved_columns)
    validate_sql(sql, allowed_tables, allowed_cols)
    try:
        parsed = sqlglot.parse_one(sql, read="postgres")
        declared_placeholders = {n.name for n in parsed.find_all(exp.Placeholder, exp.Parameter)}
    except Exception as exc:
        raise UnsafeSQLError("SQL could not be parsed for parameter binding") from exc
    if declared_placeholders != set(bound.keys()):
        raise UnsafeSQLError("Bound parameters do not match the compiled template")

    settings = get_settings()
    if source.kind == "csv":
        csv_path = Path(source.connection_ref)
        if not csv_path.is_file():
            raise ToolUnsafeError("Uploaded CSV file is no longer available")
        con = duckdb.connect(database=":memory:")
        try:
            q_path = csv_path.as_posix().replace("'", "''")
            con.execute(
                f"CREATE VIEW \"{table}\" AS SELECT * FROM read_csv_auto('{q_path}', "
                "header=true, all_varchar=true, ignore_errors=true)"
            )
            con.execute("SET max_execution_time = 2000")
            try:
                con.execute("EXPLAIN " + sql, bound).fetchall()
            except Exception as exc:
                raise UnsafeSQLError("Query plan could not be produced; execution blocked") from exc
            try:
                csv_result = con.execute(sql, bound)
                columns = [d[0] for d in csv_result.description]
                rows = [dict(zip(columns, [str(v) if isinstance(v, bytes) else v for v in row])) for row in csv_result.fetchall()]
            except Exception as exc:
                raise UnsafeSQLError("Query execution failed under CSV isolation") from exc
        finally:
            con.close()
    else:
        engine = read_only_engine()
        with engine.connect() as conn:
            conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            conn.exec_driver_sql(f"SET LOCAL statement_timeout = '{int(settings.statement_timeout_ms)}ms'")
            try:
                conn.exec_driver_sql("EXPLAIN " + sql, bound)
            except Exception as exc:
                raise UnsafeSQLError("Query plan could not be produced; execution blocked") from exc
            try:
                pg_result = conn.exec_driver_sql(sql, bound)
                columns = list(pg_result.keys())
                rows = [dict(zip(columns, [str(v) if isinstance(v, bytes) else v for v in row])) for row in pg_result.fetchall()]
            except Exception as exc:
                raise UnsafeSQLError("Query execution failed under the read-only role") from exc

    contract = session.execute(
        select(Contract).where(Contract.id == tool.contract_id)
    ).scalar_one_or_none()

    return ToolExecuteResponse(
        tool_id=tool.id,
        tool_name=tool.name,
        contract_version=contract.version if contract else None,
        sql=sql,
        rows=rows[:limit],
        row_count=len(rows[:limit]),
        masked_columns=masked_columns,
        policy_refs=policy_refs,
        role=role,
    )
