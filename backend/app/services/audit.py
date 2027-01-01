"""Append-only, metadata-only audit records."""

from typing import Any
from uuid import uuid4

from sqlalchemy.orm import Session

from app.db.models import AuditLog


def record_audit(
    session: Session,
    *,
    tenant_id: str,
    actor_id: str,
    action: str,
    object_type: str,
    object_id: str,
    outcome: str,
    metadata: dict[str, Any] | None = None,
) -> AuditLog:
    entry = AuditLog(
        id=str(uuid4()),
        tenant_id=tenant_id,
        actor_id=actor_id,
        action=action,
        object_type=object_type,
        object_id=object_id,
        outcome=outcome,
        metadata_jsonb=metadata or {},
        redacted=True,
    )
    session.add(entry)
    return entry
