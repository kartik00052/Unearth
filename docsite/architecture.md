# Architecture

Unearth is a **local-first modular slice** (D38): FastAPI + PostgreSQL + DuckDB for the implemented vertical slice, with strict service boundaries and read-only enforcement.

## Implemented runtime (current)

| Component | Current implementation |
|---|---|
| API | FastAPI app (`backend/app/main.py`) exposing `/api/v1/*` |
| Metadata DB | PostgreSQL 17 (`docker-compose.yml`, port `5433:5432`) + Alembic migrations |
| Source data | Read-only `legacy_demo` Postgres schema + uploaded CSV files queried via DuckDB |
| Profiling | Deterministic stats + FK overlap candidates + Presidio PII detection (`services/profiler.py`) |
| Semantic proposals | Ollama ODCS v3.2 proposal path with deterministic labeled fallback when Ollama is offline (`services/contracts.py`) |
| Tool compile/enforce | Parameterized `SELECT`-only compiler (`services/compiler.py`), `sqlglot` + EXPLAIN/read-only checks (`services/enforcement.py`) |
| Policy | Default-deny compiled decisions (`services/policy.py`) |
| Drift | Snapshot/type diff marks affected tools `unsafe` (`services/drift.py`) |
| MCP | Streamable HTTP MCP at `/mcp` via `mcp==2.4.0` `MCPServer` (`backend/mcp_runtime/server.py`) |
| Frontend | D36 React workbench using generated OpenAPI client (`frontend/src/api/generated`) |

## Data/control flow

```mermaid
flowchart LR
    SRC["Read-only DB / CSV upload"] --> PROF["Profiler + PII flags"]
    PROF --> PROP["ODCS proposal (Ollama or deterministic fallback)"]
    PROP --> HITL["Human review/approval"]
    HITL --> COMP["Compile parameterized SELECT-only tools"]
    COMP --> MCP["MCP / API execution"]
    MCP --> ENF["Policy + sqlglot + EXPLAIN + read-only role"]
    ENF --> AUD["Append-only metadata-only audit"]
    PROF --> DRIFT["Drift check"]
    DRIFT -->|"column_type_changed etc."| UNSAFE["Mark tools unsafe"]
```

## Safety boundaries

- Source access is read-only; execution uses a read-only DB role for SQL sources.
- SQL is parameterized and `SELECT`-only; `SELECT *` is rejected; validation happens before execution.
- LLM path receives stats/profile evidence for proposals; deterministic fallback is used when Ollama is unavailable; no LLM is in the SQL enforcement path.
- Audit records are metadata-only and append-only (no raw customer values).
- MCP requires Bearer JWT in request context and records `mcp.tool_call` audit events.

## Explicitly deferred (not active)

Redis/MinIO server, SeaweedFS signed bundles/`status.json`, Procrastinate/outbox bus, PyTorch 25-label classifier, PDF/glossary ingestion, NetworkX lineage UI, Helm/Locust. These appear only as historical decisions/roadmap context, not active runtime components.
