"""Drift detection: schema snapshot diff and tool circuit breaker."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import SchemaSnapshot, Source, Tool
from app.db.session import read_only_engine
from app.schemas import DriftCheckResponse, DriftEvent
from app.services.profiler import schema_snapshot_from_engine


def _diff_snapshots(
    source_id: str,
    baseline: dict[str, dict[str, str]],
    current: dict[str, dict[str, str]],
) -> list[DriftEvent]:
    events: list[DriftEvent] = []
    now = datetime.now(UTC)
    for table in sorted(set(baseline) - set(current)):
        events.append(DriftEvent(id=str(uuid4()), source_id=source_id, kind="table_removed", object_ref=table, detail="Table missing from source", detected_at=now))
    for table in sorted(set(current) - set(baseline)):
        events.append(DriftEvent(id=str(uuid4()), source_id=source_id, kind="table_added", object_ref=table, detail="New table detected", detected_at=now))
    for table in sorted(set(baseline) & set(current)):
        old, new = baseline[table], current[table]
        for col in sorted(set(old) - set(new)):
            events.append(DriftEvent(id=str(uuid4()), source_id=source_id, kind="column_removed", object_ref=f"{table}.{col}", detail=f"Was {old[col]}", detected_at=now))
        for col in sorted(set(new) - set(old)):
            events.append(DriftEvent(id=str(uuid4()), source_id=source_id, kind="column_added", object_ref=f"{table}.{col}", detail=f"Now {new[col]}", detected_at=now))
        for col in sorted(set(old) & set(new)):
            if old[col] != new[col]:
                events.append(DriftEvent(id=str(uuid4()), source_id=source_id, kind="column_type_changed", object_ref=f"{table}.{col}", detail=f"{old[col]} -> {new[col]}", detected_at=now))
    return events


def check_drift(session: Session, tenant_id: str, source_id: str) -> DriftCheckResponse:
    source = session.execute(
        select(Source).where(Source.tenant_id == tenant_id, Source.id == source_id)
    ).scalar_one_or_none()
    if source is None:
        raise NotFoundError("Source not found")
    baseline_row = session.execute(
        select(SchemaSnapshot)
        .where(SchemaSnapshot.tenant_id == tenant_id, SchemaSnapshot.source_id == source_id)
        .order_by(SchemaSnapshot.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()
    if baseline_row is None:
        raise NotFoundError("No approved schema snapshot exists for this source")

    current = schema_snapshot_from_engine(read_only_engine())
    events = _diff_snapshots(source_id, baseline_row.snapshot_json, current)
    unsafe_tools: list[str] = []
    if events:
        affected_tables = {e.object_ref.split(".")[0] for e in events}
        tools = list(
            session.execute(
                select(Tool).where(
                    Tool.tenant_id == tenant_id,
                    Tool.source_id == source_id,
                    Tool.status == "approved",
                )
            ).scalars().all()
        )
        for tool in tools:
            if tool.table_name in affected_tables:
                tool.status = "unsafe"
                unsafe_tools.append(tool.id)
        session.commit()
    return DriftCheckResponse(
        source_id=source_id,
        has_drift=bool(events),
        events=events,
        unsafe_tool_ids=unsafe_tools,
        checked_at=datetime.now(UTC),
    )
