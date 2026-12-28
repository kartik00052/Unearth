# Architecture

Unearth is a **modular monolith first**: one codebase, strict module boundaries, and a single PostgreSQL metadata store, designed so that individual modules can be extracted into services later without a rewrite (D1, D16, `WORKFLOW.md` §4).

!!! note "Target design"
    This page documents the accepted architecture. Implementation status is tracked in [Roadmap & Phase Status](reference/roadmap.md); the Phase 0 repo contains scaffolding and stubs, not yet the full runtime described here.

---

## Modular monolith first

The control plane is FastAPI with plain `def` routes using synchronous SQLAlchemy 2.x sessions (`psycopg` 3, D18). Modules are bounded contexts under `backend/app/modules/<module>/`:

`identity` · `audit` · `sources` · `profiling` · `semantics` · `tools` · `policy` · `evals` · `drift` · `lineage` · `reports`

Each module exposes a small, typed public surface:

| File | Role |
|---|---|
| `facade.py` | The only importable interface to this module from another module |
| `events.py` | Public event schemas this module emits or subscribes to |
| `router.py` | Thin HTTP layer: validate → call service → return response model |
| `service.py` | Business logic, transaction boundary, authorization, audit |
| `repo.py` | Database queries only; routers never touch sessions for queries |
| `models.py` | SQLAlchemy tables; `schemas.py` Pydantic request/response shapes |
| `domain/` | Pure logic: no HTTP, no DB session |
| `jobs.py` | Idempotent background jobs |

**Boundary rules (enforced by an AST architecture test in CI, `WORKFLOW.md` §4.6):**

- Import another module only through its `facade` / `events`; absolute imports only.
- No cross-module foreign keys or joins.
- `core` and `platform` never import `modules`.
- `backend/ml` trains offline; the API only loads versioned artifacts.
- `mcp_runtime` imports nothing from `app.modules` and never reads the metadata database (A5, D32).

---

## Database ownership

One PostgreSQL 17 instance and **one Alembic history with exactly one head** (D16, D24a). Every table carries `id` (UUID), `tenant_id`, `created_at` and `updated_at` in UTC.

- **One Postgres schema per module** plus `platform`. Models declare `MetaData(schema=...)`. This makes `pg_dump -n <schema>` the future data-move path.
- **Row-level security as a backstop (D4):** migrations run as an owner role (`unearth_migrator`), the app runs as a non-owner role (`unearth_app`). Each request transaction runs `SET LOCAL app.tenant_id = '<uuid>'`; RLS policies compare `tenant_id` to it. Two-tenant isolation tests are required.
- **Blobs and files live in SeaweedFS (S3 API), never in Postgres (D26).** Uploaded originals and signed contract bundles are stored there; `mcp_runtime` loads bundles from SeaweedFS without metadata DB access.

`platform.outbox_events` holds transactional outbox rows. Lineage is stored in `lineage_nodes` and `lineage_edges` (Postgres) and analyzed with NetworkX (D17) — no graph database.

---

## Async jobs and events

- **Procrastinate on PostgreSQL**, behind a `JobQueue` port, with the `jobs` table as source of truth (D25; supersedes D6). Procrastinate migrations are included in the Alembic history via `procrastinate.contrib.alembic:versions` in `version_locations`. **No Redis.**
- **Transactional outbox + in-process event bus (D21):** a module writes an event row to `platform.outbox_events` in the same transaction as its own change; a dispatcher delivers events to idempotent subscribers. Events are Pydantic models with `event_id`, `tenant_id`, `occurred_at`, `schema_version`.
- **Jobs are idempotent and resumable** (`AGENTS.md` §7.7): status transitions `queued → running → succeeded | failed | cancelled`, progress, human-readable error summary, timeouts, bounded retries, and cancellation checks between chunks.
- A single **correlation id** per request is propagated into jobs, LLM calls, spans and logs (A12).

---

## Security model

| Guarantee | Enforcement |
|---|---|
| Authentication on every route except `GET /api/v1/health` | Local email + password with argon2id, 15-minute JWT access token, rotating hashed refresh token; per-tenant scoped API keys for agents/runtime (D3) |
| Tenant isolation in depth | `tenant_id` on every table and repo method, plus Postgres RLS backstop (D4) |
| Source credentials protected at rest | AES-GCM envelope encryption via `core/secrets.py` with `key_id`; UI only sees "set / not set" (A7) |
| Source access is read-only | Dedicated read-only role on the source, statement timeouts and row limits; write attempts are tested to fail |
| Only safe SQL runs | `sqlglot` validates all tool SQL at compile time and again before execution, including inside `mcp_runtime` (D35c) |
| LLMs see minimal data | Gateway accepts only `MaskedPayload` (A6, D12). Default is stats-only; masked samples are off by default, enabled per source, at most five masked values per non-PII column, and audited metadata-only (D35a) |
| Source text is untrusted | Column names, values and comments are never treated as instructions; instructions and data stay in separate labelled sections |
| Bundles cannot be silently altered | Ed25519 signatures with `key_id`, immutable contract bundles in SeaweedFS (D22), expiring `status.json` with replay protection, fail-closed `mcp_runtime` (D32) |
| Actions are traceable | `modules/audit/` records every request returning customer-derived data, every tool call, approval and policy change — metadata only, never values (D35b) |

---

## System design and workflow diagrams

### Full pipeline

```mermaid
flowchart TB
    SRC["Customer data<br/>read-only SQL or CSV / Excel"] --> ING["1. Sources & Ingestion<br/>connectors, sniffer, SeaweedFS, DuckDB"]
    ING --> PROF["2. Profiling<br/>stats, value-overlap FKs, Presidio PII"]
    PROF --> INF["3. Semantic Inference Cascade<br/>rules → PyTorch CPU MLP → LiteLLM → LangGraph"]
    INF --> REV["4. Decode Review<br/>raw | evidence | meaning, human approval"]
    REV --> TOOLS["5. Tools, Policy & Signing<br/>4 SELECT-only templates, compiled rules"]
    TOOLS --> BUNDLE["Signed contract bundle + expiring status.json<br/>Ed25519 + key_id"]
    BUNDLE --> RUNTIME["6. mcp_runtime<br/>fail-closed, sqlglot, local masking, bounded audit"]
    RUNTIME --> AGENT["AI agent<br/>typed read-only tools"]
    PROF --> DRIFT["7. Evals, Drift & Lineage<br/>PSI / KS / embedding, NetworkX blast radius"]
    DRIFT -->|"drift: mark affected tools unsafe"| REV
    TOOLS --> DRIFT
```

### Request lifecycle (tool call at runtime)

```mermaid
sequenceDiagram
    participant A as AI agent
    participant R as mcp_runtime
    participant S as SeaweedFS status.json
    participant D as Data source
    A->>R: call typed tool
    R->>S: verify bundle signature, key_id, expiry, replay
    alt invalid, expired or revoked
        R-->>A: refuse (fail closed)
    else valid
        R->>R: validate inputs, apply compiled policy
        R->>R: validate SQL with sqlglot
        R->>D: bound, read-only SELECT
        D-->>R: rows
        R->>R: mask locally, append metadata-only audit
        R-->>A: typed result
    end
```

### Future Phase 7 microservice extraction path

**Not started.** `WORKFLOW.md` §6 permits extraction only when the human opens Phase 7 and a measured trigger exists (documented in `docs/results/`): different scaling profile, security boundary, release cadence, failure isolation, or runtime needs.

```mermaid
flowchart LR
    subgraph Monolith["Modular monolith (Phases 0–6)"]
        M["Control plane<br/>facade + events + outbox"]
    end
    M -->|"1. already separate"| R["mcp_runtime<br/>bundle only"]
    M -->|"2. split worker pools by queue"| W["profiling / inference / evals / reports workers"]
    M -->|"3. connector agent"| C["profiling connector<br/>runs in customer network"]
    M -->|"4. GPU / LLM-heavy"| S["semantics inference service"]
    M -->|"5. periodic bursty"| D["drift + evals schedulers"]
```

The control plane (`identity`, `audit`, `tools` metadata, `policy` definitions, `lineage`, `reports`) stays in the monolith. Extraction uses feature flags and a per-module `*_client` switch (`inproc` / `http`, D23 proposed), facade contract tests run against both implementations, and no two modules split in the same release.
