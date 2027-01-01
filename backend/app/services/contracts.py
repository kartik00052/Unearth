"""ODCS v3.2 semantic proposals via local Ollama with deterministic fallback."""

import json
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import httpx
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ConflictError, NotFoundError
from app.db.models import Contract, ContractField, Source
from app.schemas import ColumnProfile, ContractResponse, FieldProposal, ProfileResponse

ODCS_VERSION = "3.2.0"

TOKEN_MEANINGS: dict[str, str] = {
    "cst": "customer",
    "ord": "order",
    "li": "line item",
    "sku": "stock keeping unit",
    "st": "state",
    "cd": "code",
    "fl": "flag",
    "nm": "name",
    "dt": "date",
    "amt": "amount",
    "qty": "quantity",
    "bal": "balance",
    "crdt": "credit",
    "hld": "hold",
    "stat": "status",
    "email": "email address",
}

KNOWN_COLUMNS: dict[str, tuple[str, list[str], float]] = {
    "cust.cst_st_cd": ("Customer state code (two-letter postal code)", ["state", "region"], 0.88),
    "cust.cst_crdt_hld_fl": ("Customer credit hold flag", ["credit hold", "blocked account"], 0.9),
    "cust.cst_email": ("Customer email address", ["email", "contact"], 0.95),
}


class OllamaField(BaseModel):
    table_name: str
    column_name: str
    meaning: str
    synonyms: list[str] = Field(default_factory=list)
    never_do: list[str] = Field(default_factory=list)
    confidence: float = 0.5


class OllamaProposal(BaseModel):
    fields: list[OllamaField] = Field(default_factory=list)


def _stats_only_payload(profile: ProfileResponse) -> dict[str, Any]:
    """Build the minimum stats-only payload; never include raw values or PII columns' samples."""
    return {
        "odcs_version": ODCS_VERSION,
        "tables": profile.tables,
        "columns": [
            {
                "table": c.table_name,
                "column": c.column_name,
                "type": c.data_type,
                "null_rate": c.null_rate,
                "distinct_count": c.distinct_count,
                "pii_types": c.pii_types,
                "numeric_range": [c.min_value, c.max_value]
                if c.min_value is not None and not c.pii_types
                else None,
            }
            for c in profile.columns
        ],
        "relationships": [r.model_dump() for r in profile.relationships],
    }


def deterministic_field(col: ColumnProfile) -> FieldProposal:
    key = f"{col.table_name}.{col.column_name}"
    provenance: dict[str, Any] = {
        "source": "table.column",
        "table_column": key,
        "proposal_engine": "deterministic_rules",
        "profile_facts": {
            "data_type": col.data_type,
            "null_rate": col.null_rate,
            "distinct_count": col.distinct_count,
        },
    }
    if key in KNOWN_COLUMNS:
        meaning, synonyms, confidence = KNOWN_COLUMNS[key]
    else:
        parts = col.column_name.lower().split("_")
        expanded = [TOKEN_MEANINGS.get(p, p) for p in parts]
        meaning = " ".join(expanded).capitalize()
        synonyms = [p for p in expanded if p in TOKEN_MEANINGS.values()]
        confidence = 0.72 if any(p in TOKEN_MEANINGS for p in parts) else 0.45
    confidence = round(max(0.1, confidence - (0.15 if col.null_rate > 0.5 else 0.0)), 3)
    never_do: list[str] = []
    if col.pii_types:
        never_do.append("never do: expose raw values to AI agents, logs, or exports")
    if "cd" in col.column_name.lower() or "stat" in col.column_name.lower():
        never_do.append("never do: assume code labels without a verified glossary")
    if "amt" in col.column_name.lower() or "bal" in col.column_name.lower():
        never_do.append("never do: sum monetary values across currencies without confirmation")
    return FieldProposal(
        id=str(uuid4()),
        table_name=col.table_name,
        column_name=col.column_name,
        meaning=meaning,
        synonyms=synonyms,
        context={"never_do": never_do, "odcs_version": ODCS_VERSION},
        confidence=confidence,
        provenance_jsonb=provenance,
        status="proposed",
    )


def _ollama_propose(profile: ProfileResponse) -> dict[tuple[str, str], OllamaField]:
    settings = get_settings()
    prompt = (
        "You propose business meanings for legacy database columns from statistics only.\n"
        "Return JSON with a 'fields' array; each object has table_name, column_name, meaning,\n"
        "synonyms (list), never_do (list of short safety rules), confidence (0..1).\n"
        "Never invent table or column names. Use 'unknown' as meaning when evidence is weak.\n"
        "STATS:\n" + json.dumps(_stats_only_payload(profile))
    )
    try:
        with httpx.Client(timeout=settings.ollama_timeout_seconds) as client:
            resp = client.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0},
                },
            )
            resp.raise_for_status()
            parsed = OllamaProposal.model_validate_json(resp.json()["response"])
        valid_keys = {(c.table_name, c.column_name) for c in profile.columns}
        return {
            (f.table_name, f.column_name): f
            for f in parsed.fields
            if (f.table_name, f.column_name) in valid_keys
        }
    except (httpx.HTTPError, ValueError, KeyError):
        return {}


def create_proposal(session: Session, tenant_id: str, source: Source, profile: ProfileResponse) -> ContractResponse:
    existing = session.execute(
        select(func.max(Contract.version)).where(
            Contract.tenant_id == tenant_id, Contract.source_id == source.id
        )
    ).scalar_one_or_none()
    version = (existing or 0) + 1
    ollama_fields = _ollama_propose(profile)
    fields: list[ContractField] = []
    odcs_models: dict[str, dict[str, Any]] = {}

    for col in profile.columns:
        base = deterministic_field(col)
        override = ollama_fields.get((col.table_name, col.column_name))
        if override is not None and override.meaning.lower() != "unknown":
            base.meaning = override.meaning[:600]
            base.synonyms = override.synonyms[:10]
            base.context["never_do"] = override.never_do[:5] or base.context["never_do"]
            base.provenance_jsonb["proposal_engine"] = "ollama:" + get_settings().ollama_model
            base.provenance_jsonb["ollama_confidence"] = override.confidence
        base.provenance_jsonb["relationships"] = [
            f"{r.from_table}.{r.from_column} -> {r.to_table}.{r.to_column}"
            for r in profile.relationships
            if r.from_table == col.table_name or r.to_table == col.table_name
        ]
        fields.append(
            ContractField(
                id=base.id,
                tenant_id=tenant_id,
                contract_id="",
                table_name=base.table_name,
                column_name=base.column_name,
                meaning=base.meaning,
                synonyms=base.synonyms,
                context=base.context,
                confidence=base.confidence,
                provenance_jsonb=base.provenance_jsonb,
                status="proposed",
            )
        )
        odcs_models.setdefault(col.table_name, {}).setdefault("fields", {})[col.column_name] = {
            "description": base.meaning,
            "synonyms": base.synonyms,
            "context": base.context,
            "provenance": f"{col.table_name}.{col.column_name}",
            "data_type": col.data_type,
        }

    contract_id = str(uuid4())
    odcs: dict[str, Any] = {
        "dataContractSpecification": ODCS_VERSION,
        "id": f"urn:unearth:{source.id}:v{version}",
        "info": {"title": source.name, "version": version, "status": "proposed"},
        "models": odcs_models,
    }
    contract = Contract(
        id=contract_id,
        tenant_id=tenant_id,
        source_id=source.id,
        version=version,
        status="draft",
        odcs_json=odcs,
    )
    for field in fields:
        field.contract_id = contract_id
    session.add(contract)
    session.add_all(fields)
    session.commit()
    return contract_to_response(contract, fields)


def contract_to_response(contract: Contract, fields: list[ContractField]) -> ContractResponse:
    return ContractResponse(
        id=contract.id,
        source_id=contract.source_id,
        version=contract.version,
        status=contract.status,
        odcs_version=ODCS_VERSION,
        fields=[
            FieldProposal(
                id=f.id,
                table_name=f.table_name,
                column_name=f.column_name,
                meaning=f.meaning,
                synonyms=f.synonyms,
                context=f.context,
                confidence=f.confidence,
                provenance_jsonb=f.provenance_jsonb,
                status=f.status,
            )
            for f in fields
        ],
        approved_by=contract.approved_by,
        approved_at=contract.approved_at,
        created_at=contract.created_at,
    )


def get_contract(session: Session, tenant_id: str, contract_id: str) -> ContractResponse:
    contract = session.execute(
        select(Contract).where(Contract.tenant_id == tenant_id, Contract.id == contract_id)
    ).scalar_one_or_none()
    if contract is None:
        raise NotFoundError("Contract not found")
    fields = list(
        session.execute(
            select(ContractField).where(ContractField.contract_id == contract.id)
        ).scalars().all()
    )
    return contract_to_response(contract, fields)


def approve_contract(session: Session, tenant_id: str, contract_id: str, actor_id: str) -> ContractResponse:
    contract = session.execute(
        select(Contract).where(Contract.tenant_id == tenant_id, Contract.id == contract_id)
    ).scalar_one_or_none()
    if contract is None:
        raise NotFoundError("Contract not found")
    if contract.status == "approved":
        raise ConflictError("Approved contracts are immutable; propose a new version instead")
    now = datetime.now(UTC)
    contract.status = "approved"
    contract.approved_by = actor_id
    contract.approved_at = now
    contract.odcs_json["info"]["status"] = "approved"
    fields = list(
        session.execute(
            select(ContractField).where(ContractField.contract_id == contract.id)
        ).scalars().all()
    )
    for field in fields:
        field.status = "approved"
    session.commit()
    return contract_to_response(contract, fields)
