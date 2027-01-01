"""Thin HTTP routers: validate -> service -> typed response, with audit records."""

from pathlib import Path
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, File, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import AdminUser, CurrentUser, DbSession, ReviewerUser
from app.core.errors import AuthRequiredError, FileRejectedError, NotFoundError
from app.core.security import issue_token, verify_password
from app.db.models import AuditLog, Contract, ContractField, Source, Tool, User
from app.db.session import read_only_engine
from app.schemas import (
    AuditResponse,
    ContractListResponse,
    ContractResponse,
    DriftCheckResponse,
    FieldEditRequest,
    HealthResponse,
    LoginRequest,
    LoginResponse,
    PolicyDecisionRequest,
    PolicyDecisionResponse,
    PolicyMatrixResponse,
    ProfileResponse,
    SourceCreate,
    SourceListResponse,
    SourceResponse,
    ToolExecuteRequest,
    ToolExecuteResponse,
    ToolListResponse,
    ToolResponse,
    UploadResponse,
)
from app.services import audit, compiler, contracts, drift, enforcement, policy, profiler

router = APIRouter()

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"


def _source_response(source: Source) -> SourceResponse:
    return SourceResponse(
        id=source.id,
        tenant_id=source.tenant_id,
        name=source.name,
        kind=source.kind,
        connection_ref=source.connection_ref,
        created_at=source.created_at,
    )


def _require_source(session: Session, tenant_id: str, source_id: str) -> Source:
    source = session.execute(
        select(Source).where(Source.tenant_id == tenant_id, Source.id == source_id)
    ).scalar_one_or_none()
    if source is None:
        raise NotFoundError("Source not found")
    return source


@router.get("/api/v1/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse()


@router.post("/api/v1/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, session: DbSession) -> LoginResponse:
    user = session.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise AuthRequiredError("Invalid email or password")
    audit.record_audit(
        session,
        tenant_id=user.tenant_id,
        actor_id=user.id,
        action="auth.login",
        object_type="user",
        object_id=user.id,
        outcome="succeeded",
    )
    session.commit()
    return LoginResponse(
        access_token=issue_token(user.id, user.tenant_id, user.role),
        role=user.role,
        tenant_id=user.tenant_id,
    )


@router.get("/api/v1/me", response_model=dict[str, Any])
def me(user: CurrentUser) -> dict[str, Any]:
    return {"user_id": user.user_id, "tenant_id": user.tenant_id, "role": user.role}


@router.post("/api/v1/sources", response_model=SourceResponse, status_code=201)
def create_source(
    payload: SourceCreate,
    session: DbSession,
    user: ReviewerUser,
) -> SourceResponse:
    source = Source(
        id=str(uuid4()),
        tenant_id=user.tenant_id,
        name=payload.name,
        kind=payload.kind,
        connection_ref=payload.connection_ref,
    )
    session.add(source)
    audit.record_audit(
        session,
        tenant_id=user.tenant_id,
        actor_id=user.user_id,
        action="source.create",
        object_type="source",
        object_id=source.id,
        outcome="succeeded",
        metadata={"kind": payload.kind},
    )
    session.commit()
    return _source_response(source)


@router.get("/api/v1/sources", response_model=SourceListResponse)
def list_sources(
    session: DbSession,
    user: CurrentUser,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> SourceListResponse:
    base = select(Source).where(Source.tenant_id == user.tenant_id)
    total = int(session.execute(select(func.count()).select_from(base.subquery())).scalar_one())
    rows = list(session.execute(base.order_by(Source.created_at.desc()).limit(limit).offset(offset)).scalars().all())
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="source.list", object_type="source", object_id="*", outcome="succeeded")
    session.commit()
    return SourceListResponse(items=[_source_response(r) for r in rows], limit=limit, offset=offset, total=total)


@router.post("/api/v1/sources/{source_id}/profile", response_model=ProfileResponse)
def profile_source(
    source_id: str,
    session: DbSession,
    user: ReviewerUser,
) -> ProfileResponse:
    source = _require_source(session, user.tenant_id, source_id)
    if source.kind != "postgres":
        raise FileRejectedError("Use /api/v1/uploads to profile an uploaded CSV")
    snapshot, columns, relationships = profiler.profile_source(read_only_engine())
    result = profiler.persist_profile(session, user.tenant_id, source.id, snapshot, columns, relationships)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="source.profile", object_type="source", object_id=source.id, outcome="succeeded", metadata={"columns": len(columns), "relationships": len(relationships)})
    session.commit()
    return result


@router.get("/api/v1/profiles/{source_id}", response_model=ProfileResponse)
def get_profile(source_id: str, session: DbSession, user: CurrentUser) -> ProfileResponse:
    _require_source(session, user.tenant_id, source_id)
    result = profiler.latest_profile(session, user.tenant_id, source_id)
    if result is None:
        raise NotFoundError("No profile exists for this source")
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="profile.read", object_type="profile", object_id=result.id, outcome="succeeded")
    session.commit()
    return result


@router.post("/api/v1/uploads", response_model=UploadResponse, status_code=201)
def upload_csv(
    session: DbSession,
    user: ReviewerUser,
    file: Annotated[UploadFile, File()],
) -> UploadResponse:
    if not (file.filename or "").lower().endswith(".csv"):
        raise FileRejectedError("Only .csv uploads are supported")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_DIR / f"{uuid4()}.csv"
    size = 0
    with dest.open("wb") as out:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > profiler.MAX_CSV_BYTES:
                dest.unlink(missing_ok=True)
                raise FileRejectedError("Upload exceeds the 25 MB limit")
            out.write(chunk)
    table_name = "csv_" + (file.filename or "upload").lower().replace(".csv", "").replace("-", "_")
    table_name = "".join(ch for ch in table_name if ch.isalnum() or ch == "_") or "csv_data"
    try:
        snapshot, columns = profiler.profile_csv_file(dest, table_name)
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    source = Source(
        id=str(uuid4()),
        tenant_id=user.tenant_id,
        name=file.filename or "upload.csv",
        kind="csv",
        connection_ref=str(dest),
    )
    session.add(source)
    session.flush()
    result = profiler.persist_profile(session, user.tenant_id, source.id, snapshot, columns, [])
    audit.record_audit(
        session,
        tenant_id=user.tenant_id,
        actor_id=user.user_id,
        action="source.upload",
        object_type="source",
        object_id=source.id,
        outcome="succeeded",
        metadata={"filename": file.filename, "columns": len(columns)},
    )
    session.commit()
    return UploadResponse(
        source_id=source.id,
        profile_id=result.id,
        filename=file.filename or "upload.csv",
        tables=result.tables,
        column_count=len(columns),
    )


@router.post("/api/v1/sources/{source_id}/propose", response_model=ContractResponse)
def propose_contract(
    source_id: str,
    session: DbSession,
    user: ReviewerUser,
) -> ContractResponse:
    source = _require_source(session, user.tenant_id, source_id)
    profile = profiler.latest_profile(session, user.tenant_id, source_id)
    if profile is None:
        raise NotFoundError("Profile the source before proposing meanings")
    result = contracts.create_proposal(session, user.tenant_id, source, profile)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="contract.propose", object_type="contract", object_id=result.id, outcome="succeeded", metadata={"version": result.version})
    session.commit()
    return result


@router.get("/api/v1/contracts", response_model=ContractListResponse)
def list_contracts(
    session: DbSession,
    user: CurrentUser,
    source_id: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> ContractListResponse:
    base = select(Contract).where(Contract.tenant_id == user.tenant_id)
    if source_id:
        base = base.where(Contract.source_id == source_id)
    total = int(session.execute(select(func.count()).select_from(base.subquery())).scalar_one())
    rows = list(session.execute(base.order_by(Contract.created_at.desc()).limit(limit).offset(offset)).scalars().all())
    items = [
        contracts.contract_to_response(
            row,
            list(session.execute(select(ContractField).where(ContractField.contract_id == row.id)).scalars().all()),
        )
        for row in rows
    ]
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="contract.list", object_type="contract", object_id="*", outcome="succeeded")
    session.commit()
    return ContractListResponse(items=items, limit=limit, offset=offset, total=total)


@router.get("/api/v1/contracts/{contract_id}", response_model=ContractResponse)
def get_contract(contract_id: str, session: DbSession, user: CurrentUser) -> ContractResponse:
    result = contracts.get_contract(session, user.tenant_id, contract_id)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="contract.read", object_type="contract", object_id=contract_id, outcome="succeeded")
    session.commit()
    return result


@router.patch("/api/v1/contracts/{contract_id}/fields/{field_id}", response_model=ContractResponse)
def edit_contract_field(
    contract_id: str,
    field_id: str,
    payload: FieldEditRequest,
    session: DbSession,
    user: ReviewerUser,
) -> ContractResponse:
    field = session.execute(
        select(ContractField).where(
            ContractField.id == field_id,
            ContractField.contract_id == contract_id,
            ContractField.tenant_id == user.tenant_id,
        )
    ).scalar_one_or_none()
    if field is None:
        raise NotFoundError("Field not found")
    contract = session.execute(
        select(Contract).where(Contract.id == contract_id, Contract.tenant_id == user.tenant_id)
    ).scalar_one_or_none()
    if contract is None or contract.status == "approved":
        raise NotFoundError("Draft contract not found or already approved")
    field.meaning = payload.meaning
    if payload.synonyms is not None:
        field.synonyms = payload.synonyms[:10]
    if payload.context is not None:
        field.context = payload.context
    field.provenance_jsonb["reviewed_by"] = user.user_id
    session.commit()
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="contract.field_edit", object_type="contract", object_id=contract_id, outcome="succeeded")
    session.commit()
    return contracts.get_contract(session, user.tenant_id, contract_id)


@router.post("/api/v1/contracts/{contract_id}/approve", response_model=ContractResponse)
def approve_contract(
    contract_id: str,
    session: DbSession,
    user: ReviewerUser,
) -> ContractResponse:
    result = contracts.approve_contract(session, user.tenant_id, contract_id, user.user_id)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="contract.approve", object_type="contract", object_id=contract_id, outcome="succeeded")
    session.commit()
    return result


@router.post("/api/v1/contracts/{contract_id}/compile", response_model=list[ToolResponse])
def compile_contract(
    contract_id: str,
    session: DbSession,
    user: ReviewerUser,
) -> list[ToolResponse]:
    result = compiler.compile_tools(session, user.tenant_id, contract_id)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="tool.compile", object_type="contract", object_id=contract_id, outcome="succeeded", metadata={"tools": len(result)})
    session.commit()
    return result


@router.get("/api/v1/tools", response_model=ToolListResponse)
def list_tools(
    session: DbSession,
    user: CurrentUser,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> ToolListResponse:
    base = select(Tool).where(Tool.tenant_id == user.tenant_id)
    total = int(session.execute(select(func.count()).select_from(base.subquery())).scalar_one())
    rows = list(session.execute(base.order_by(Tool.created_at.desc()).limit(limit).offset(offset)).scalars().all())
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="tool.list", object_type="tool", object_id="*", outcome="succeeded")
    session.commit()
    return ToolListResponse(items=[compiler.tool_to_response(r) for r in rows], limit=limit, offset=offset, total=total)


@router.post("/api/v1/tools/{tool_id}/execute", response_model=ToolExecuteResponse)
def execute_tool(
    tool_id: str,
    payload: ToolExecuteRequest,
    session: DbSession,
    user: CurrentUser,
) -> ToolExecuteResponse:
    result = enforcement.execute_tool(session, user.tenant_id, tool_id, payload.params, user.role)
    audit.record_audit(
        session,
        tenant_id=user.tenant_id,
        actor_id=user.user_id,
        action="tool.execute",
        object_type="tool",
        object_id=tool_id,
        outcome="succeeded",
        metadata={"contract_version": result.contract_version, "row_count": result.row_count, "masked_columns": result.masked_columns, "role": user.role},
    )
    session.commit()
    return result


@router.get("/api/v1/policies", response_model=PolicyMatrixResponse)
def get_policies(session: DbSession, user: CurrentUser) -> PolicyMatrixResponse:
    result = policy.list_decisions(session, user.tenant_id)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="policy.read", object_type="policy", object_id="*", outcome="succeeded")
    session.commit()
    return result


@router.post("/api/v1/policies", response_model=PolicyDecisionResponse, status_code=201)
def add_policy(
    payload: PolicyDecisionRequest,
    session: DbSession,
    user: AdminUser,
) -> PolicyDecisionResponse:
    result = policy.create_decision(session, user.tenant_id, payload.role, payload.object_ref, payload.effect)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="policy.create", object_type="policy", object_id=result.id, outcome="succeeded", metadata={"role": payload.role, "object_ref": payload.object_ref, "effect": payload.effect})
    session.commit()
    return result


@router.post("/api/v1/sources/{source_id}/drift-check", response_model=DriftCheckResponse)
def drift_check(
    source_id: str,
    session: DbSession,
    user: ReviewerUser,
) -> DriftCheckResponse:
    result = drift.check_drift(session, user.tenant_id, source_id)
    audit.record_audit(session, tenant_id=user.tenant_id, actor_id=user.user_id, action="source.drift_check", object_type="source", object_id=source_id, outcome="succeeded", metadata={"has_drift": result.has_drift, "unsafe_tools": len(result.unsafe_tool_ids)})
    session.commit()
    return result


@router.get("/api/v1/audit", response_model=AuditResponse)
def list_audit(
    session: DbSession,
    user: AdminUser,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> AuditResponse:
    base = select(AuditLog).where(AuditLog.tenant_id == user.tenant_id)
    total = int(session.execute(select(func.count()).select_from(base.subquery())).scalar_one())
    rows = list(session.execute(base.order_by(AuditLog.created_at.desc()).limit(limit).offset(offset)).scalars().all())
    return AuditResponse(
        items=[
            {
                "id": r.id,
                "actor_id": r.actor_id,
                "action": r.action,
                "object_type": r.object_type,
                "object_id": r.object_id,
                "outcome": r.outcome,
                "created_at": r.created_at,
                "redacted": r.redacted,
            }
            for r in rows
        ],
        limit=limit,
        offset=offset,
        total=total,
    )
