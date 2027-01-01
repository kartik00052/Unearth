"""Pydantic v2 request and response schemas."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.core.security import Role


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any = None


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    role: str
    tenant_id: str


class UserResponse(BaseModel):
    id: str
    tenant_id: str
    email: str
    role: str


class SourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    kind: Literal["postgres", "csv"] = "postgres"
    connection_ref: str = Field(default="legacy_demo", max_length=512)


class SourceResponse(BaseModel):
    id: str
    tenant_id: str
    name: str
    kind: str
    connection_ref: str
    created_at: datetime


class SourceListResponse(BaseModel):
    items: list[SourceResponse]
    limit: int
    offset: int
    total: int


class ColumnProfile(BaseModel):
    table_name: str
    column_name: str
    data_type: str
    count: int
    null_count: int
    null_rate: float
    distinct_count: int
    min_value: str | None = None
    max_value: str | None = None
    top_values: list[str] = Field(default_factory=list)
    histogram: list[int] = Field(default_factory=list)
    pii_types: list[str] = Field(default_factory=list)


class RelationshipSuggestion(BaseModel):
    from_table: str
    from_column: str
    to_table: str
    to_column: str
    overlap_ratio: float
    evidence: str


class ProfileResponse(BaseModel):
    id: str
    source_id: str
    tables: list[str]
    columns: list[ColumnProfile]
    relationships: list[RelationshipSuggestion]
    created_at: datetime


class FieldProposal(BaseModel):
    id: str
    table_name: str
    column_name: str
    meaning: str
    synonyms: list[str] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)
    confidence: float
    provenance_jsonb: dict[str, Any] = Field(default_factory=dict)
    status: str = "proposed"


class ContractResponse(BaseModel):
    id: str
    source_id: str
    version: int
    status: str
    odcs_version: str = "3.2.0"
    fields: list[FieldProposal]
    approved_by: str | None = None
    approved_at: datetime | None = None
    created_at: datetime


class ContractListResponse(BaseModel):
    items: list[ContractResponse]
    limit: int
    offset: int
    total: int


class FieldEditRequest(BaseModel):
    meaning: str = Field(min_length=1, max_length=600)
    synonyms: list[str] | None = None
    context: dict[str, Any] | None = None


class UploadResponse(BaseModel):
    source_id: str
    profile_id: str
    filename: str
    tables: list[str]
    column_count: int


class ToolResponse(BaseModel):
    id: str
    source_id: str
    contract_id: str
    name: str
    description: str
    table_name: str
    sql_template: str
    input_schema: dict[str, Any]
    allowed_columns: list[str]
    status: str
    created_at: datetime


class ToolListResponse(BaseModel):
    items: list[ToolResponse]
    limit: int
    offset: int
    total: int


class ToolExecuteRequest(BaseModel):
    params: dict[str, Any] = Field(default_factory=dict)


class ToolExecuteResponse(BaseModel):
    tool_id: str
    tool_name: str
    contract_version: int | None = None
    sql: str
    rows: list[dict[str, Any]]
    row_count: int
    masked_columns: list[str]
    policy_refs: list[str]
    role: str


class PolicyDecisionRequest(BaseModel):
    role: Role
    object_ref: str = Field(min_length=1, max_length=256)
    effect: Literal["allow", "mask", "deny"]


class PolicyDecisionResponse(BaseModel):
    id: str
    role: str
    object_ref: str
    effect: str
    created_at: datetime


class PolicyMatrixResponse(BaseModel):
    items: list[PolicyDecisionResponse]
    default_effect: Literal["deny"] = "deny"


class DriftEvent(BaseModel):
    id: str
    source_id: str
    kind: str
    object_ref: str
    detail: str
    detected_at: datetime


class DriftCheckResponse(BaseModel):
    source_id: str
    has_drift: bool
    events: list[DriftEvent]
    unsafe_tool_ids: list[str]
    checked_at: datetime


class AuditResponse(BaseModel):
    items: list[dict[str, Any]]
    limit: int
    offset: int
    total: int


class EvalCaseResponse(BaseModel):
    name: str
    passed: bool
    detail: str


class EvalRunResponse(BaseModel):
    total: int
    passed: int
    false_allows: int
    cases: list[EvalCaseResponse]
