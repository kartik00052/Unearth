"""Compiled default-deny allow/mask/deny policy per role and object."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import PolicyDecision
from app.schemas import PolicyDecisionResponse, PolicyMatrixResponse

Effect = str


def effective_effect(
    decisions: list[PolicyDecision], role: str, table: str, column: str
) -> Effect:
    """Most-specific match wins; default deny when nothing matches."""
    candidates = [
        (3, d.effect, d.id)
        for d in decisions
        if d.role == role and d.object_ref == f"{table}.{column}"
    ]
    candidates.extend(
        (2, d.effect, d.id)
        for d in decisions
        if d.role == role and d.object_ref == f"{table}.*"
    )
    candidates.extend(
        (1, d.effect, d.id) for d in decisions if d.role == role and d.object_ref == "*"
    )
    if not candidates:
        return "deny"
    candidates.sort(key=lambda item: (item[0], item[2]))
    return str(candidates[-1][1])


def list_decisions(session: Session, tenant_id: str) -> PolicyMatrixResponse:
    rows = list(
        session.execute(
            select(PolicyDecision)
            .where(PolicyDecision.tenant_id == tenant_id)
            .order_by(PolicyDecision.role, PolicyDecision.object_ref)
        ).scalars().all()
    )
    return PolicyMatrixResponse(
        items=[
            PolicyDecisionResponse(
                id=r.id, role=r.role, object_ref=r.object_ref, effect=r.effect, created_at=r.created_at
            )
            for r in rows
        ]
    )


def create_decision(
    session: Session, tenant_id: str, role: str, object_ref: str, effect: str
) -> PolicyDecisionResponse:
    now = datetime.now(UTC)
    row = PolicyDecision(
        id=str(uuid4()),
        tenant_id=tenant_id,
        role=role,
        object_ref=object_ref,
        effect=effect,
        created_at=now,
    )
    session.add(row)
    session.commit()
    return PolicyDecisionResponse(
        id=row.id, role=row.role, object_ref=row.object_ref, effect=row.effect, created_at=row.created_at
    )
