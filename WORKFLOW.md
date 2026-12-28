# WORKFLOW.md — Unearth: build order, architecture, and per-file instructions

> One file for coding agents. It covers: the rules you must follow, the target architecture
> (modular monolith first, microservices later), every phase in order, and what to write in each file.
> **Read Sections 0–3 at the start of every session.** Then read only the phase you are working on.
> Long-form rules and the UI design direction live in `AGENTS.md` (Sections 22–23). This file does not
> replace them for UI work. If sources conflict, follow the priority order in Section 0 and report the conflict.

---

## 0. How to use this file

**The project documents are four files in the repository root:** `AGENTS.md`, `WORKFLOW.md`, `unearth-decisions.md`, `README.md`.
Do not create other Markdown files (approved exception: root `frontend.md`, D34, authoritative frontend spec). Status lives in Section 14 of this file, decisions and the data model in `unearth-decisions.md`, setup and commands in `README.md`, and script-generated metrics (not Markdown) in `docs/results/`.

**Priority when instructions conflict**
1. The human's latest explicit instruction
2. `unearth-decisions.md`
3. `WORKFLOW.md` (this file)
4. `AGENTS.md`
5. Code already in the repo
6. Your own assumptions (label them `ASSUMPTION:`)

**Each task:** read Section 14 (status) and `unearth-decisions.md` → pick one small task from the current phase → follow the loop in Section 3 → report with real command output → update Section 14.

**Never start Phase N+1 until the human marks Phase N complete in Section 14.**

---

## 1. Source document state

All decisions, the data model (Section 5 of `unearth-decisions.md`), and dataset documentation (Section 6 of `unearth-decisions.md`) live in `unearth-decisions.md`; security and API rules live in `AGENTS.md` §7–8 and Section 8 of this file; setup and commands live in `README.md`. The historical conflicts C1–C6 were resolved by D1–D6 and the `uv run` convention (Section 9). No separate decision or architecture Markdown files are created (approved exception: root `frontend.md`, D34, authoritative frontend spec).

---

## 2. Project snapshot

**Unearth** turns an undocumented legacy database (or CSV exports) into a versioned, tested, permissioned **semantic contract** for AI agents, and re-validates it when data changes.

**Pipeline:** Connect/Upload → Profile → Infer meaning (rules → PyTorch classifier → LLM → human review) → Approve → Compile typed tools → Enforce policy → Evaluate → Watch for drift → Re-validate.

**Stack:** FastAPI (sync `def` routes, SQLAlchemy 2.x sync sessions, `psycopg` 3), Pydantic v2, Alembic, PostgreSQL (metadata and Procrastinate jobs, D25), SeaweedFS (files, D26), DuckDB (CSV/Excel), LangGraph + LiteLLM (inference, D31), PyTorch (classifier), compiled policy rules (authorization, D30), `sqlglot` (SQL validation), Presidio (PII), React + TypeScript + Vite + TanStack Query + Tailwind + shadcn/ui + `@xyflow/react` (D29), `uv` for Python, Node 22+.

**Non-goals:** a general chatbot; any write access to customer databases; free-form SQL by agents; features beyond the current phase.

**Glossary (use these exact terms):** Source, Upload, Profile, Evidence, Concept, Semantic map, Confidence, Review, Tool, Contract, Policy, Eval, Drift, Impact, Lineage, Tenant, Job. (Definitions: `AGENTS.md` §6. UI labels: `AGENTS.md` §22.8.)

---

## 3. The operating loop (every task)

### 3.1 Golden rules (condensed; full text in `AGENTS.md` §2)
1. **Never invent** libraries, functions, flags, env vars, file paths, endpoints, or columns. Verify in the installed package first (`uv pip show`, `help()`, read source), then repo usage, then official docs for the **installed version**. If unsure, write `UNVERIFIED:` and ask.
2. **Read before you write.** Open every file you edit, its neighbours, and its tests. `grep` for an existing implementation first.
3. **One task = one small diff.** No drive-by refactors. Only create files that exist in the planned structure.
4. **No new dependency** without approval (state why, alternative, licence, maintenance health).
5. **No fake success.** Claim "passes" only with real command output; otherwise write `NOT RUN: reason`. No hardcoded fake returns (use `raise NotImplementedError`). Never weaken, skip, or delete a failing test.
6. **No silent failure.** No bare `except`, no `except Exception: pass`.
7. **Safety:** no secrets in code/logs/tests; customer data reaches an LLM only masked (`AGENTS.md` §7.4, D35a); source DB access is read-only and every SQL string is validated (`AGENTS.md` §7.3, D35c); every endpoint with customer-derived data has authn, authz, and an audit record (`AGENTS.md` §7.6, D35b).
8. **Do not touch:** real `.env`, `contracts/openapi.json` and `frontend/src/api/generated/` (generated only), applied Alembic migrations, `node_modules`, `.git`.
9. **Stop and ask** when blocked or ambiguous (3.4). Same fix failing 3 times → stop.

### 3.2 Steps
1. **Orient:** read Section 14 (status), `unearth-decisions.md`, the files you will touch, and their tests. `git status` and `git log -5 --oneline`. Do not start on a dirty tree without telling the human.
2. **Restate:** goal, acceptance criteria, out of scope, assumptions.
3. **Plan** (template in Section 10.1). Wait for human approval if the task touches more than ~5 files or changes a schema, API, or dependency.
4. **Implement test-first in small steps.** Conventional Commits on a feature branch (`feat/<phase>-<topic>`). Never commit to `main`.
5. **Verify** with real output (Section 9).
6. **Self-review** (Section 10.3).
7. **Report** (Section 10.2).
8. **Update memory:** Section 14 (status), `unearth-decisions.md` for decisions and table changes, `README.md` for demo path/runbook.

### 3.3 Definition of Done (every task)
Lint clean, types clean, relevant tests pass (new ones included), architecture test passes (4.6), structure checker clean for the phase, docs updated, report delivered with real output.

### 3.4 When to stop and ask
Contradicts `unearth-decisions.md`, `AGENTS.md`, this file, or the phase; needs a new dependency, top-level folder, or API contract change; a migration would alter existing data; ambiguous in a way that changes design; cannot verify a library API; about to delete data or tests; unclear privacy impact; docs and code disagree.
Use the BLOCKED template (Section 10.4) with a recommended default.

---

## 4. Target architecture: modular monolith first

### 4.1 Deployables (one codebase, separate processes)

| Process | Entry | Purpose | Scales by |
|---|---|---|---|
| `api` | `app.main:app` | HTTP control plane; thin handlers | replicas (stateless) |
| `worker` | `app.platform.jobs.worker` | Runs Procrastinate jobs (profiling, inference, compile, evals, drift, reports) | worker count per queue |
| `mcp_runtime` | `backend/mcp_runtime` | Serves generated tools to agents; **customers run this** | replicas next to the customer's data |
| `ml` (offline) | `backend/ml` | Training and evaluation; **never imported by api or worker** | n/a |
| `frontend` | `frontend/` | React dashboard | CDN/static |

The `api`, `worker` image targets are built from the same code with different commands. This already separates scaling concerns before any microservice exists.

### 4.2 Modules (bounded contexts)

| Module | Owns (tables / data) | Replaces (from `AGENTS.md`) |
|---|---|---|
| `identity` | `tenants`, `users`, roles, API keys | `users`, auth |
| `audit` | `audit_events` (append-only) | `models/audit.py` |
| `sources` | `sources`, `uploads`; connectors; ingestion; encrypted credentials | `connectors/`, `ingestion/` |
| `profiling` | `profiles`, `profile_columns`, `relationship_candidates`, PII flags | `profiling/` |
| `semantics` | `concepts`, `semantic_map_versions`, `proposals`, `reviews`; classifier loader; LLM gateway; LangGraph graphs | `inference/` |
| `tools` | `tools`, `tool_versions`; compiler; `sql_validator`; contract bundles | `compiler/` |
| `policy` | policy definitions; compiled allow/mask/deny rules; masking; row/column filters; permission tester; `PolicyEngine` (D30) | `policy/` |
| `evals` | `eval_cases`, `eval_runs`, results | `evals/` |
| `drift` | `snapshots`, `drift_events`; schedulers; alerts | `drift/` |
| `lineage` | `lineage_nodes`, `lineage_edges`; NetworkX analysis | `lineage/` |
| `reports` | `reports` metadata; templates | `reports/` |

**Platform (shared, no business rules):** `core/` (config, errors, logging, request context, secrets, ids, clock), `db/` (base, session), `platform/events/` (event bus, outbox), `platform/jobs/` (job table, `JobQueue` interface, worker), `platform/observability/`.

### 4.3 Target layout (D1, accepted)

```
backend/app/
├── main.py                      # create_app(): mount routers, error handlers, middleware
├── core/                        # config.py errors.py logging.py request_context.py secrets.py ids.py clock.py security.py deps.py
├── db/                          # base.py (DeclarativeBase, naming convention, mixins) session.py
├── platform/
│   ├── events/                  # bus.py outbox.py (table + dispatcher)
│   ├── jobs/                    # models.py (jobs table) queue.py (JobQueue interface) procrastinate_queue.py worker.py
│   └── observability/           # tracing.py metrics.py
└── modules/
    └── <module>/
        ├── facade.py            # PUBLIC API of the module: Protocol + DTOs (Pydantic). Nothing else is importable from outside.
        ├── events.py            # events this module publishes (Pydantic). Public.
        ├── router.py            # HTTP, thin: validate → call service → return
        ├── schemas.py           # request/response Pydantic models
        ├── service.py           # use cases, transaction boundary, authz check, audit call
        ├── repo.py              # queries only
        ├── models.py            # SQLAlchemy models (module's own schema)
        ├── jobs.py              # worker job entry points for this module
        └── domain/              # pure logic (no HTTP, no DB session)
backend/ml/                      # training code (not imported by app)
backend/mcp_runtime/             # standalone runtime
backend/tests/{unit,integration,e2e,fixtures}/<module>/
```

### 4.4 Module rules (enforced by tests, not by good intentions)
1. **Public surface = `facade.py` + `events.py` only.** Another module may import `app.modules.X.facade` and `app.modules.X.events`; nothing else from `X`.
2. **Facades exchange DTOs (Pydantic), never ORM objects and never sessions.**
3. **Each module owns its tables.** No SQL that touches another module's tables. No cross-module joins.
4. **No foreign-key constraints across modules.** Store the other module's id; validate through its facade. (Reason: lets a module move to its own database later.) A reconciliation test per relationship checks no orphans.
5. **Dependency direction:** `router → service → (repo, domain, other modules' facades) → models`. `domain/` imports no `router`, `service`, `repo`, or `db`. `platform` and `core` never import from `modules`.
6. **Modules react to each other through events when the reaction is not part of the caller's own transaction** (e.g. drift detected → tools marked `unsafe`). Use a facade call when the caller needs an answer now.
7. **Use absolute imports only.**
8. **Tenant id comes from the auth context**, passed into every facade method as an explicit `tenant_id` argument. No module reads it from request bodies.

### 4.5 Mapping to the layout in `AGENTS.md` §5
If the human rejects the module-first layout: keep the old folders and use the "Replaces" column in 4.2 as an ownership map. Name files by module (`services/sources_service.py`, `db/repositories/sources_repo.py`) and apply rules 4.4 (1)–(8) with the same architecture test adapted to the old paths.

### 4.6 Architecture test (write in Phase 0; runs in CI)
`backend/tests/unit/test_import_boundaries.py` — scans every `.py` under `app/modules` with `ast`, and fails if a file in module A imports from `app.modules.B.<anything except facade or events>`, or uses a relative import. It also fails if `app.core`/`app.platform` import `app.modules`.

```python
import ast
import pathlib

MODULES_ROOT = pathlib.Path(__file__).resolve().parents[2] / "app" / "modules"
PUBLIC = {"facade", "events"}


def _imported_modules(path: pathlib.Path) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom):
            if node.level > 0:
                out.append(("<relative>", node.lineno))
            elif node.module:
                out.append((node.module, node.lineno))
        elif isinstance(node, ast.Import):
            out.extend((a.name, node.lineno) for a in node.names)
    return out


def test_modules_only_import_each_other_through_facade_or_events() -> None:
    violations: list[str] = []
    for py in MODULES_ROOT.rglob("*.py"):
        owner = py.relative_to(MODULES_ROOT).parts[0]
        for mod, line in _imported_modules(py):
            if mod == "<relative>":
                violations.append(f"{py}:{line} relative import")
                continue
            parts = mod.split(".")
            if parts[:2] == ["app", "modules"] and len(parts) >= 3 and parts[2] != owner:
                if len(parts) < 4 or parts[3] not in PUBLIC:
                    violations.append(f"{py}:{line} imports {mod}")
    assert not violations, "\n".join(violations)
```
(Import symbols from `app.modules.X.facade`, never `from app.modules.X import ...`.) Extend with a second test for the `core`/`platform` rule. `import-linter` may replace this later (needs approval as a dependency).

### 4.7 Cross-module communication

**Facade (synchronous, needs an answer):**
```python
# app/modules/sources/facade.py
from typing import Protocol
from uuid import UUID
from pydantic import BaseModel


class SourceSummary(BaseModel):
    id: UUID
    tenant_id: UUID
    kind: str  # "postgres" | "mysql" | "mssql" | "csv_set"
    status: str


class SourcesFacade(Protocol):
    def get_source(self, *, tenant_id: UUID, source_id: UUID) -> SourceSummary: ...
```
`service.py` provides the in-process implementation. A later HTTP client implements the same Protocol (Section 6).

**Events (asynchronous reaction):** a module writes an event row to the `platform_outbox` table **in the same transaction** as its own change. A dispatcher (worker) delivers events to subscribers. Subscribers must be **idempotent** (events can be delivered twice). Events are Pydantic models with `event_id`, `tenant_id`, `occurred_at`, `schema_version`.
Examples: `SourceProfiled`, `SemanticMapApproved`, `ToolApproved`, `DriftDetected`, `ToolMarkedUnsafe`, `EvalRunCompleted`.

### 4.8 Database ownership
- One PostgreSQL instance and **one Alembic history (exactly one head)** at first.
- **One Postgres schema per module** (`sources`, `profiling`, …) plus `platform`. Models set `MetaData(schema=...)`. This makes `pg_dump -n <schema>` the future data move. Verify Alembic multi-schema behaviour (`include_schemas`, `version_table_schema`) on the installed version before use.
- Every table has `id` (UUID), `tenant_id`, `created_at`, `updated_at` (UTC).
- Blobs/files live in SeaweedFS (S3 API), never in Postgres (D26).

### 4.9 Architecture improvements (each is a proposal; becomes real only through a `D<n>` entry in `unearth-decisions.md`)

| ID | Improvement | Why | Decision |
|---|---|---|---|
| A1 | Module-first layout with public facades and an architecture test | Makes microservice extraction mechanical; prevents the monolith from becoming spaghetti | D1 |
| A2 | Schema-per-module and no cross-module FKs | Data can move with the module | D1, D16 |
| A3 | Transactional outbox + in-process event bus | Reliable module reactions now; swap transport for a broker later without changing modules | D21 |
| A4 | Tenant isolation in depth: `tenant_id` on every table, repo methods require `tenant_id`, and PostgreSQL row-level security as a backstop | One missed filter must not leak another customer's data. Test with two tenants. | D4 |
| A5 | Signed, immutable **contract bundle** (JSON in SeaweedFS via S3 API) per approved contract version; `mcp_runtime` loads the bundle with Ed25519 + `key_id`, replay protection, and fail-closed behaviour (D32), and never reads the metadata database | Runtime can be deployed in the customer's network with only read-only source access and the bundle | D22, D32 |
| A6 | `MaskedPayload` type: the LLM gateway **accepts only** `MaskedPayload`, produced only by `policy.masking` | Makes "no raw data to an LLM" a type error, not a convention | D12 |
| A7 | Source credentials encrypted at rest through `core/secrets.py` (envelope encryption; key from environment/KMS); UI only sees "set" status | Customer DB credentials are the highest-value data we hold | D3 |
| A8 | `JobQueue` interface in front of Procrastinate; `jobs` table is the source of truth, queue is transport | Swap queue without touching modules | D25 |
| A9 | Thread-pool and DB-pool sizing rule for sync routes: FastAPI runs `def` routes in a worker thread pool; set DB `pool_size + max_overflow` to at least the allowed concurrent route threads, and test under load | Prevents "pool exhausted" under concurrency with sync routes | D18 |
| A10 | Feature flags and a per-module `*_client` switch (`inproc` / `http`) | Safe, reversible extraction | D23 |
| A11 | Contract tests for every facade (the same test suite runs against the in-process implementation and, later, the HTTP client) | Proves a service split did not change behaviour | D1 |
| A12 | `JOB`/event/request correlation id propagated everywhere; OpenTelemetry from Phase 0 (no-op exporter) | Distributed tracing works the day we split | D24 |

Do not add anything beyond this list without a new entry in `unearth-decisions.md`. Prefer boring and explicit (`AGENTS.md` §13.6).

---

## 5. Phases, tasks, and what goes in each file

Conventions for every table below: **File** = path under `backend/app/modules/<module>/` unless a full path is shown. **Tests** are written first.
For each new file, also add its test file under `backend/tests/{unit,integration}/<module>/`.

### Phase 0 — Foundations

**Approved for Phase 0 (D7, D24, D25, D27, D28, D33):** `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `psycopg[binary]`, `alembic`, `procrastinate[alembic]`, `pytest`, `httpx`, `testcontainers`, `ruff`, `mypy`, `pre-commit`, `PyJWT`, `argon2-cffi`, `opentelemetry-api`, `opentelemetry-sdk`, plus the standard Vite React-TS packages, `typescript ~6.0.2`, `@hey-api/openapi-ts@0.99.0`, and `oxlint` in `frontend/`. Everything else waits for its phase; lockfiles are committed with hashes, CI uses `uv sync --locked` / `npm ci`, and no release younger than 14 days is adopted unless it is a security fix (D33).

| # | Task | File(s) | What to write |
|---|---|---|---|
| 0.0 | Inspect repo state (D14) | Section 14, `unearth-decisions.md` | List what exists (`Makefile`, `docker-compose.yml`, `.env.example`, `scripts/`, `frontend/`, decision entries in `unearth-decisions.md`), compare with Phase 0 (Section 5), and report gaps; record status in Section 14. |
| 0.1 | Verify documentation content | `AGENTS.md`, `WORKFLOW.md`, `unearth-decisions.md`, `README.md` | Check that required content exists in the four files: status (`WORKFLOW.md` §14; template `AGENTS.md` Appendix A), decisions (`unearth-decisions.md` D1–D34), data model (`unearth-decisions.md` §5), security (`AGENTS.md` §7, `unearth-decisions.md` §3 and §9), architecture (`WORKFLOW.md` §4), API conventions (`AGENTS.md` §7, `WORKFLOW.md` §8), dataset sources (`unearth-decisions.md` §6), generated metrics (`docs/results/`), and setup/commands (`README.md`). List anything missing; do not invent it. Runbook and demo-script sections are added to `README.md` when built (Phase 6). |
| 0.2 | Tooling config | `backend/pyproject.toml` | `requires-python`, dependencies, `[tool.ruff]`, `[tool.mypy] strict = true`, `[tool.pytest.ini_options]`. Pin via `uv.lock`. |
| 0.3 | Settings | `core/config.py` (path: `backend/app/core/config.py`) | See snippet below. Names must match `.env.example`. |
| 0.4 | Errors | `backend/app/core/errors.py` | `AppError` base + subclasses from taxonomy (Section 8.4) and one handler producing `{"error": {"code","message","details"}}`. |
| 0.5 | Logging + request context | `core/logging.py`, `core/request_context.py` | JSON logs via stdlib `logging`; middleware sets a correlation id (from header or generated) in a `ContextVar`; every log line includes it. Never log secrets/values. |
| 0.6 | DB base + session | `db/base.py`, `db/session.py`, `core/deps.py` | See snippet below. |
| 0.7 | App factory + health | `main.py`, `modules/health/router.py` | `create_app()`; `GET /api/v1/health` (the only unauthenticated route); register error handlers + middleware. |
| 0.8 | Alembic | `backend/alembic.ini`, `backend/alembic/env.py` | Import `Base.metadata` (all modules' models via one `app/db/registry.py` import list); create one empty baseline revision so `alembic heads` shows one head (D24). |
| 0.9 | Platform stubs | `platform/events/bus.py`, `outbox.py`, `platform/jobs/queue.py` | Interfaces and `# STATUS: not implemented (Phase N)` stubs raising `NotImplementedError`. |
| 0.10 | Architecture test | `tests/unit/test_import_boundaries.py` | Section 4.6. |
| 0.11 | Tests | `tests/unit/test_health.py`, `tests/unit/test_errors.py` | Health returns 200 and payload; an `AppError` maps to the standard shape. |
| 0.12 | Scripts | `scripts/check_structure.py`, `backend/scripts/export_openapi.py` | Checker lists missing planned paths per `--phase N`; exporter writes `contracts/openapi.json` deterministically (sorted keys). |
| 0.13 | Local infra | `docker-compose.yml`, `.env.example`, `infra/docker/` | Postgres, SeaweedFS (S3 API) with healthchecks and named volumes; env names only in `.env.example`. One multi-target Dockerfile (`api`, `worker`). |
| 0.14 | Makefile | `Makefile` | Targets: `test lint typecheck openapi client up down migrate`. Each calls the `uv run ...` command (Section 9). |
| 0.16 | Frontend skeleton | `frontend/` | Vite + React + TS strict; builds; no feature code yet. |
| 0.15 | CI + pre-commit | `.github/workflows/ci-backend.yml`, `ci-frontend.yml`, `.pre-commit-config.yaml` | Backend: lint, types, tests, `alembic heads`, openapi-is-current check. Frontend: install, lint, build. |
| 0.17 | Observability hook | `platform/observability/tracing.py` | OpenTelemetry setup with no-op exporter by default (A12). Verify package API first. |

Task 0.16 runs before 0.15 (D24).

**Snippets (verify against installed versions before use)**

```python
# backend/app/core/config.py
from functools import lru_cache
from pathlib import Path
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(REPO_ROOT / ".env"), extra="ignore")

    env: str = "local"
    database_url: SecretStr
    redis_url: str
    db_pool_size: int = 10
    db_max_overflow: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # fields come from the environment
```

```python
# backend/app/db/session.py
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

SessionLocal = sessionmaker(autoflush=False, expire_on_commit=False)


def init_engine(url: str, *, pool_size: int, max_overflow: int) -> Engine:
    engine = create_engine(url, pool_size=pool_size, max_overflow=max_overflow, pool_pre_ping=True)
    SessionLocal.configure(bind=engine)
    return engine


# backend/app/core/deps.py
from collections.abc import Iterator


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```
Transaction rule: **the service calls `session.commit()` once at the end of a use case**; routers and repos never commit. Closing the session rolls back anything uncommitted.

**Acceptance:** `uv run python ../scripts/check_structure.py --phase 0` clean; `uv run pytest -q` passes; `uv run ruff check .` clean; `uv run mypy app` clean; `uv run alembic heads` shows one head; `npm run build` ok; `docker compose config -q` ok; CI green on first commit.

### Phase 1 — Data in (backend only)

**New dependencies to request:** `duckdb`, `minio` (or S3 client — check), `python-multipart`, a password hasher (per D3), `cryptography` (A7), `presidio-analyzer` (+ its NLP model, check size/licence), `chardet` or `charset-normalizer` (compare; choose one).

Order of work (each row is one or more small tasks):

| # | Module | File | What to write | Key tests (expected values computed independently) |
|---|---|---|---|---|
| 1.1 | platform | `platform/jobs/models.py` | `jobs` table: id, tenant_id, type, status (`queued/running/succeeded/failed/cancelled`), progress (0–100), error_summary, idempotency_key (unique with tenant+type), payload (JSON, no raw customer values), correlation_id, timestamps. | Unique idempotency key; status transitions. |
| 1.2 | platform | `platform/jobs/queue.py`, `procrastinate_queue.py`, `worker.py` | `JobQueue` Protocol (`enqueue`, `cancel`); Procrastinate implementation on PostgreSQL (D25); worker settings; job wrapper that records status, catches errors, writes `failed` with summary, honours cancel flag. | Run a job twice → no duplicates; failure recorded; cancel between chunks. |
| 1.3 | identity | `models.py`, `repo.py`, `service.py`, `router.py`, `facade.py` | `tenants`, `users`; auth per D3; `get_current_principal` dependency returning `Principal(tenant_id, user_id, roles)`; `/auth` routes. | Unauthenticated → 401 on every non-health route (parametrised over all routes). Two-tenant isolation test. |
| 1.4 | audit | `models.py`, `service.py`, `facade.py` | Append-only `audit_events`; `facade.record(...)`; scope per `AGENTS.md` §7.6 (D35b). | Row written for the full scope in `AGENTS.md` §7.6; no update/delete path. |
| 1.5 | sources | `models.py` | `sources` (kind, name, status, encrypted credentials ref, options JSON), `uploads` (filename, size, sha256, storage_key, status). | Migration up/down/up on empty and populated DB. |
| 1.6 | platform/core | `core/secrets.py` | Encrypt/decrypt credentials (A7). Key from env. Never log plaintext. | Round-trip; wrong key fails; plaintext never appears in `repr`. |
| 1.7 | sources | `connectors/base.py` | `SourceConnector` Protocol: `test_connection`, `list_tables`, `describe_table` (columns, types, keys), `sample_rows(limit, seed)`, `profile_aggregates(...)`. Result types are Pydantic. | Shared **conformance suite** parameterised over all connectors (`AGENTS.md` §21.4). |
| 1.8 | sources | `connectors/sql_connector.py` | Read-only role; set read-only transaction/session options where the dialect supports it; statement timeout; row limit; identifiers from catalog + dialect quoting; bound parameters only. | A write attempt (INSERT/UPDATE/DELETE/DDL) fails. |
| 1.9 | sources | `connectors/csv_connector.py` | Wraps DuckDB per-upload (isolated file). Implements the same Protocol. | Same conformance suite. |
| 1.10 | sources | `connectors/registry.py` | Map `kind` → connector class; connection-form schema exposed via API (frontend form is generated from it). | Unknown kind → `VALIDATION_ERROR`. |
| 1.11 | sources | `ingestion/file_sniffer.py` | Detect encoding, delimiter, header row. Never assume UTF-8/comma. | Semicolon, tab, pipe delimiters; UTF-16; BOM; quoted newlines. |
| 1.12 | sources | `ingestion/type_inference.py` | Per-column type guess incl. mixed date formats. | Mixed date formats, leading zeros kept as text, locale numbers. |
| 1.13 | sources | `ingestion/sanitizers.py` | Size/extension/content-type checks; CSV-injection (`=`, `+`, `-`, `@`) sanitiser **for exports**. | Each injection prefix; oversize → `FILE_REJECTED` (413). |
| 1.14 | sources | `ingestion/storage.py`, `loader.py` | Stream upload to SeaweedFS (S3 API; never whole file in memory); streaming load into DuckDB. | Generated large file streamed under a memory bound. |
| 1.15 | sources | `service.py`, `router.py` | `POST /sources`, `POST /sources/{id}/test`, `POST /uploads` (chunked, idempotent by content hash), paginated `GET` lists. `tenant_id` from principal only. | Every documented error code raised by a test; pagination max limit. |
| 1.16 | profiling | `domain/stats.py` | Counts, distinct, null rate, min/max, top values, distributions. Sampling deterministic by seed; sampled stats labelled **estimate** with sample size. | Hand-checkable tiny datasets; empty/all-null/single-row/constant/high-cardinality/unicode/huge numbers. Invariants: null rate in [0,1], distinct ≤ count, min ≤ max. |
| 1.17 | profiling | `domain/keys.py`, `relationships.py` | Key candidates; relationship candidates by value overlap (inclusion dependency) as **suggestions with evidence**. | Known true FKs found; unrelated integer ID columns are not reported beyond the threshold set in the test. |
| 1.18 | profiling | `domain/pii.py` | Presidio detection; flag columns; masked top values for PII columns. | Seeded PII fixtures flagged; no raw PII in profile JSON. |
| 1.19 | profiling | `models.py`, `repo.py`, `service.py`, `jobs.py`, `router.py`, `facade.py` | Profile record = measured facts only (**no meanings**). `profile_job`: idempotent, resumable, one bad column does not abort the run. `GET /profiles/{id}`, `GET /jobs/{id}`. Publishes `SourceProfiled`. | Run twice → no duplicates; failure of one table recorded and run continues. |
| 1.20 | platform | `platform/events/outbox.py` | Outbox table + dispatcher job; subscribers idempotent. | Event written in same transaction; delivered once logically. |
| 1.21 | all | `backend/scripts/seed_demo.py`, `tests/fixtures/messy.csv` | Synthetic/public demo data only. | `messy.csv` profiles to exact expected stats. |

**Acceptance (from `AGENTS.md`):** exact stats on `messy.csv`; relationship discovery on the demo set within the set threshold; large file streamed; encoding/date/newline/injection tests; read-only role proven. **Extraction checkpoint:** `sources` and `profiling` each have a facade, events, own schema, and pass the architecture test.

### Phase 2 — First screens (frontend + minimal glue)

Read `AGENTS.md` §9, §22, §23 fully. **First deliver for approval:** screen brief, ASCII wireframe, check against the "What to avoid" list (§22.2). Do not code before approval.

| # | File | What to write |
|---|---|---|
| 2.1 | `frontend/src/index.css` | Design tokens (§22.3) as CSS variables; Tailwind theme extends from them. No hard-coded hex values elsewhere. Verify the installed Tailwind major version first. |
| 2.2 | `frontend/package.json` scripts | `generate:client` using the generated-client tool (choose and verify; needs approval). `make client` wraps it. |
| 2.3 | `src/api/generated/` | Generated only. Never edit. |
| 2.4 | `src/lib/apiClient.ts` | Thin wrapper: base URL, auth header, error-shape parsing. No hand-written endpoint calls. |
| 2.5 | `src/app/router.tsx`, `ProtectedRoute.tsx` | Routes; protected routes redirect to sign-in. |
| 2.6 | `src/app/shell/` (`Rail`, `ContextBar`, `CommandPalette`) | Left rail; context bar with the real 6-stage pipeline status; Ctrl/Cmd+K palette. |
| 2.7 | `src/hooks/useJobPolling.ts` | Poll `GET /jobs/{id}`; stop on terminal status; `aria-live` updates; cancel. |
| 2.8 | `src/features/sources/` | "Add data" page: drop zone + "Connect a database"; CSV settings as editable facts; chunked upload with progress and cancel; connection form generated from the connector schema; never echo secrets. |
| 2.9 | `src/features/profile/` | Table-first profile: virtualised table, SVG sparklines, null-rate bar, PII flag, relationship suggestions with overlap evidence. |
| 2.10 | all views | Loading skeleton → empty → error → success → large-data states. |
| 2.11 | `e2e/` | Playwright: upload CSV → see profile results; axe check. |

Remove Vite template leftovers (`src/App.tsx`, `App.css`, unused `assets/`). **Acceptance:** `make openapi && make client` regenerates cleanly with `@hey-api/openapi-ts@0.99.0` (D27); screenshots at 1440/1024/390 reviewed; keyboard-only and axe pass; `tsc` strict and `oxlint` clean (D28).

### Phase 3 — Meaning inference + review

**New dependencies to request:** `torch` (CPU), `litellm`, `langgraph` (+ Postgres checkpointer package — verify name), `pyyaml`, a metrics lib if needed. **Verify every LangGraph/LiteLLM API against the installed version (hallucination hotspot).**

| # | Area | File | What to write |
|---|---|---|---|
| 3.1 | demo | `demo/ground_truth.yaml`, `demo/uglify_schema.py` | Public/synthetic schemas with true meanings; script that renames columns to legacy-style names. |
| 3.2 | ml | `unearth-decisions.md` Section 6 | Origin, licence, label method for every dataset. |
| 3.3 | ml | `backend/ml/data/split.py` | **Split by schema/database**, never by column or row. Test: no schema in both train and test. |
| 3.4 | ml | `backend/ml/features.py`, `model.py`, `train.py` | Small CPU-friendly PyTorch model over name tokens + value statistics. Fixed seeds; log seed, data version, config, git commit. Config in `backend/ml/configs/*.yaml`. |
| 3.5 | ml | `backend/ml/calibrate.py`, `evaluate.py`, `export.py` | Temperature scaling on the validation split. Evaluate: per-class P/R/F1, confusion matrix, reliability + ECE; abstain threshold chosen on validation. Write metrics to `docs/results/` from scripts (never type metrics by hand). Export versioned, immutable artifact. |
| 3.6 | semantics | `domain/rules.py` | Deterministic name/value-pattern rules (first cascade stage). |
| 3.7 | semantics | `classifier/loader.py` | Loads the artifact; inference only; returns probabilities + artifact version. |
| 3.8 | policy | `domain/masking.py`, `facade.py` | Produces `MaskedPayload` (A6) from profile facts per `AGENTS.md` §7.4 (D35a). |
| 3.9 | semantics | `llm/gateway.py` | LiteLLM wrapper; **accepts only `MaskedPayload`**; model names from config; structured output validated against Pydantic; bounded retries; timeout; backoff with jitter; circuit breaker; cache by input fingerprint; records model, prompt version, tokens, latency, cache hit. |
| 3.10 | semantics | `prompts/*.yaml` | Versioned prompts. Data from customer sources goes in delimited data sections, never into instructions. |
| 3.11 | semantics | `graphs/state.py`, `nodes/*.py`, `graphs/column_graph.py`, `table_graph.py` | Separate nodes: gather_evidence → propose → verify → score → interrupt_review. Proposer and verifier use different prompts. **Confidence is computed**, not LLM-reported: fit a small calibrated combiner (e.g. logistic/isotonic) over classifier probability, verifier agreement, evidence strength on the validation set. Bounded loops. Persisted checkpointer. |
| 3.12 | semantics | `models.py`, `repo.py`, `service.py`, `router.py`, `jobs.py` | Versioned `semantic_map_versions` (immutable once approved; change = new version); proposals with evidence list (each pointing to a real profile fact), `unknown` flag, versions; reviews (approve/edit/reject) stored as training signal. `GET/POST /semantics…`. `inference_job`. Publishes `SemanticMapApproved`. |
| 3.13 | semantics | degrade path | If the LLM is down: classifier-only proposals with `degraded=true` and lower confidence. |
| 3.14 | frontend | `features/review/` | The Decode view (§22.1, §22.6–22.7): two layers, queue by lowest confidence, keys `J/K/A/E/X/?`, evidence panel, confidence strip + number + label, approval transition. |

**Tests:** each graph has a deterministic test with a **faked gateway** (include malformed JSON and refusals) plus an eval on `demo/ground_truth.yaml` that prints real metrics. **Acceptance:** schema-level split verified; calibration measured; "unknown" returned when evidence is weak; approvals persist.

### Phase 4 — Tools, policy, MCP

**New dependencies to request:** `sqlglot`, MCP Python SDK. **Both are hallucination hotspots — verify versions and APIs.**

| # | Area | File | What to write |
|---|---|---|---|
| 4.1 | tools | `domain/spec.py` | `ToolSpec` (Pydantic): name, business-language description, input schema, output schema, SQL template with **named parameters**, tables/columns touched, sensitivity flags. |
| 4.2 | tools | `domain/sql_validator.py` | `sqlglot` validation for all tool SQL, fixed templates included, at compile time and again before execution; see `AGENTS.md` §7.3 (D35c). Reject everything else with `UNSAFE_SQL_REJECTED`. |
| 4.3 | tools | `domain/compiler.py`, `domain/templates/` | Build specs from an approved semantic map version. Generate eval cases: typical, empty, boundary, forbidden-user. |
| 4.4 | tools | `models.py`, `service.py`, `router.py` | Tool versions; statuses `draft/approved/unsafe/retired`; approved versions immutable. |
| 4.5 | tools | `domain/bundle.py` | Build the **signed, immutable contract bundle** (A5): semantic-map version + tools + policies + eval refs; sign with Ed25519 + `key_id` and expiring status manifest (D32); write to SeaweedFS (S3 API); emit `ToolApproved`. Also generate `contracts/semantic-contract.schema.json`. |
| 4.6 | policy | `domain/rules.py`, `engine.py`, `permission_tester.py` | Compiled allow/mask/deny rules in the signed contract bundle with default deny (D30). `PolicyEngine` Protocol with the compiled-rules implementation; tenant-scoped check until then. |
| 4.7 | policy | `domain/filters.py`, `masking.py` | Row and column filters; allow/mask/deny decisions. |
| 4.8 | policy | `domain/tester.py` | Automated leak tests: prompt-injection-style inputs, cross-tenant requests, column smuggling. Output records the exact probe. |
| 4.9 | mcp_runtime | `backend/mcp_runtime/{server.py,loader.py,executor.py}` | Load a bundle; register typed tools; executor validates inputs, binds parameters, applies policy, enforces limits and timeouts, uses a read-only source role, writes an audit record. Validate tool SQL before execution with the same `sqlglot` rules (D35c) using allow-lists from the signed bundle, with no `app.modules` import and no metadata DB access. **No free-form SQL path exists.** |
| 4.10 | frontend | `features/tools/`, `features/policies/` | Tools list/detail with a "Try it" console from the input schema; policy matrix; "view as user" tester. |

**Acceptance:** generated tools never run unvalidated SQL; adversarial permission tests produce **zero leaks**; an MCP client lists and calls tools (integration test); approved tool versions immutable.
**Extraction checkpoint:** `mcp_runtime` is already its own deployable; confirm it has no import from `app.modules.*` internals (only the bundle schema).

### Phase 5 — Evals, drift, lineage

| # | Area | File | What to write |
|---|---|---|---|
| 5.1 | evals | `domain/generator.py`, `runner.py`, `promptfoo_export.py` | Generate and run evals; export for Promptfoo (verify format). Results stored per tool version. |
| 5.2 | drift | `domain/snapshot.py`, `schema_diff.py` | Snapshot compared with the last **approved** snapshot; typed drift events. |
| 5.3 | drift | `domain/stats_drift.py`, `embedding_drift.py` | PSI and KS for numeric/categorical; embedding drift for text columns. Test each against independently computed values. |
| 5.4 | lineage | `domain/graph.py`, `impact.py`, `models.py` | `lineage_nodes` / `lineage_edges` in Postgres; NetworkX for analysis. Node types: `source_table, source_column, concept, tool, policy, eval, consumer`. Edge types: `joins_to, derived_from, used_by, protected_by, tested_by`. Use these exact names. |
| 5.5 | drift | `service.py`, `jobs.py` | `drift_job` → drift events → impact via `lineage.facade` → publish `DriftDetected`. |
| 5.6 | tools | event subscriber | On `DriftDetected`, mark affected tools `unsafe` (idempotent), publish `ToolMarkedUnsafe`, schedule `eval_job`. Calls return `TOOL_UNSAFE` until re-approved. |
| 5.7 | drift | scheduler + alerts | Periodic snapshot schedule; alert records. |
| 5.8 | CI | `.github/workflows/evals-gate.yml` | Fail merges on tool-correctness or permission-safety regression. |
| 5.9 | frontend | `features/drift/`, `features/lineage/` | Core-sample timeline, schema diff, affected tools + re-approve flow; React Flow lineage with impact mode, grouping and progressive reveal. |

**Acceptance:** `demo/inject_drift.py` changes detected with measured precision/recall (script output); impact analysis returns exactly the expected set; drifted tools are `unsafe` until re-approved; eval gate fails on a deliberate regression (then revert).

### Phase 6 — Production readiness

| # | File | What to write |
|---|---|---|
| 6.1 | `reports/` + `features/reports/` | Discovery and security-review reports (HTML/PDF) from stored facts only; live preview + export. |
| 6.2 | `platform/observability/`, `infra/otel/`, `infra/prometheus/`, `infra/grafana/` | OpenTelemetry spans (connectors, profiling stages, gateway, tool executions, policy checks), Langfuse for LLM traces, metrics (job durations, queue depth, errors by code, tool latency). No raw customer values in spans. |
| 6.3 | `infra/k8s/`, `infra/helm/unearth/` | Charts for `api`, `worker` (one deployment per queue), `mcp_runtime`; probes; resource limits; secrets from the cluster. |
| 6.4 | `tests/load/` (k6 or Locust) | Real load runs; save results to `docs/results/`; check A9 pool sizing. |
| 6.5 | `README.md` (runbook + demo path), `tests/e2e/` | Runbook tested by following it from scratch; full onboarding e2e. |

**Acceptance:** documented p95 latency and throughput from real runs; runbook verified; e2e passes.

---

## 6. Phase 7 — From modular monolith to microservices

**Do this only when the human opens it in Section 14 and a measured reason exists.** Splitting early adds network failures, deployment cost, and data-consistency problems. Most of Unearth should stay one deployable.

### 6.1 Extraction triggers (need at least one, with numbers from `docs/results/`)
- Different scaling profile (e.g. LLM-heavy inference vs. light CRUD)
- Different security boundary (code that must run in the customer's network)
- Different release cadence or team ownership
- Failure isolation (a crashing job must not take the API down)
- Different runtime needs (GPU, large memory)

### 6.2 Recommended order

| Order | Unit | Why it goes first/next | Notes |
|---|---|---|---|
| 1 | `mcp_runtime` | Already separate; ships to customers | Uses bundles only (A5). |
| 2 | **Worker pools split by queue** (`profiling`, `inference`, `evals`, `reports`) | No code split; only separate deployments and scaling | Same image, different queue config. |
| 3 | `profiling` **connector agent** | Touches customer databases; can run inside the customer network and push profiles out | Outbound-only connection; credentials never leave the customer side. |
| 4 | `semantics` (inference) | LLM/GPU-heavy, independent scaling | Calls `profiling`/`policy` via facades; events for results. |
| 5 | `drift` + `evals` schedulers | Periodic, bursty | Event-driven. |
| — | Stay in the monolith | `identity`, `audit`, `tools` metadata, `policy` definitions, `lineage`, `reports` | Control plane; low load; strong consistency needs. |

### 6.3 Extraction playbook (per module — one module per PR series)

**Preconditions (all must be true):** module has a `facade.py` and `events.py`; architecture test is green; no cross-module FKs or joins (4.4); its own Postgres schema; facade contract tests exist (A11); feature flag exists (A10); correlation id and tracing work across processes.

**Steps (strangler pattern)**
1. **Freeze the facade.** Version its DTOs. Add any missing contract tests.
2. **Add the service shell:** `services/<module>/` with its own `main.py`, Dockerfile, health endpoint, config, and a copy of the module's package (the monolith keeps its copy during migration).
3. **Add an HTTP/gRPC server over the facade** (verify framework choice by a `D<n>` decision entry; HTTP + Pydantic reuses existing DTOs).
4. **Add the client** `<Module>HttpClient` implementing the same `Facade` Protocol. Add timeout, bounded retry (idempotent calls only), circuit breaker, and correlation-id propagation.
5. **Run contract tests against both** implementations (`inproc` and `http`). They must pass identically.
6. **Service-to-service auth:** signed short-lived service tokens; tenant id passed explicitly; verified on receipt. Never trust a caller-supplied tenant without a signed principal.
7. **Move data:** logical replication or `pg_dump -n <schema>` to the service's database; dual-read verification; then switch writes. Reconcile counts and checksums.
8. **Switch traffic with the flag** (`inproc` → `http`) per environment; watch error rate and latency; keep the rollback path for one release.
9. **Swap event transport** for the module (outbox dispatcher publishes to a broker chosen by a `D<n>` decision entry) while consumers stay idempotent.
10. **Delete the monolith copy** after one stable release. Update Section 4, Section 14, and `unearth-decisions.md`.

**Hard rules**
- Never share a database between two services after the split.
- Never add a synchronous call chain longer than two hops.
- Every cross-service call has a timeout and a defined failure behaviour (degrade, queue, or error code).
- Do not split two modules in the same release.
- Sagas/compensation are not allowed without a `D<n>` decision entry; prefer eventual consistency through events.

---

## 7. Frontend rules (summary; full text `AGENTS.md` §9, §22, §23)
Strict TypeScript; only the generated API client; TanStack Query for server state (check installed major); React Hook Form + Zod; Tailwind + shadcn/ui restyled through tokens; feature folders own their code; every data view has loading, empty, error, success (and large-data) states; monospace only for raw data; no template-looking UI; screenshots at 1440/1024/390 and an axe pass before reporting.

---

## 8. Cross-cutting backend standards

### 8.1 Adding an endpoint
Plural resource; actions that start work return `202` + job id; authn dependency; authz in service; tenant id from principal; declared response model (never ORM objects); every error code raised by a test; pagination with max limit; idempotency key or content-hash dedupe for creating POSTs; audit record per `AGENTS.md` §7.6; structured log without customer values.

### 8.2 Feature slice order
Schemas + errors (approval) → migration + model → repo → service → router → tests (unit, integration, API) → regenerate OpenAPI and review the diff → seed demo data → root `.md` docs (`unearth-decisions.md`, `WORKFLOW.md` Section 14, `README.md`).

### 8.3 Cross-stack slice
Slice brief with a 3–5 step demo path → approved contract → backend merged with tests → regenerate `contracts/openapi.json` (no breaking change without updating all consumers) → `make client` → frontend → e2e demo-path test → docs + report.

### 8.4 Error taxonomy (extend only via a decision entry)

| Code | HTTP | When |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Input fails schema validation |
| `NOT_FOUND` | 404 | Missing or not visible to this tenant |
| `CONFLICT` | 409 | Duplicate or version clash |
| `AUTH_REQUIRED` / `PERMISSION_DENIED` | 401 / 403 | Not signed in / not allowed |
| `SOURCE_UNREACHABLE` / `SOURCE_AUTH_FAILED` | 502 / 400 | Cannot connect / bad credentials |
| `UNSAFE_SQL_REJECTED` | 400 | Validator blocked a statement |
| `FILE_REJECTED` | 400 / 413 | Type, size, or content check failed |
| `LLM_UNAVAILABLE` / `LLM_INVALID_OUTPUT` | 503 / 502 | Gateway down / invalid output after retries |
| `TOOL_UNSAFE` | 409 | Tool paused by drift until re-approved |
| `JOB_FAILED` | 200 (job state) | Job ended in failure; details in the job record |

Messages say what happened and what to do next. No stack traces, SQL with values, or connection strings.

### 8.5 Migrations
Alembic only; autogenerate then **hand-edit**; never edit an applied migration; every migration reversible; test up/down/up on empty and populated databases; backfills are separate idempotent steps; exactly one head.

### 8.6 Jobs
Idempotency key defined and tested (run twice → no duplicates); statuses `queued → running → succeeded | failed | cancelled`; progress and error summary; timeout and bounded retry (only for safe steps); cancellation checked between chunks; correlation id carried from the request.

### 8.7 LLM usage
Only through the gateway; model names from config; structured output validated; temperature 0 for deterministic tasks; cache by fingerprint; versions recorded; cascade rules → classifier → LLM → human; customer text is untrusted data (never instructions); `unknown` is valid and preferred over guessing.

### 8.8 Testing
`unit` (no network/Docker), `integration` (real Postgres/SeaweedFS), `e2e`. Behaviour-named tests. Every bug fix starts with a failing test. LLM faked at the gateway boundary. Expected values computed independently. Never skip or weaken tests.

---

## 9. Verification commands (use `uv run`; see C2)

| Check | Command |
|---|---|
| Structure | `python scripts/check_structure.py --phase N` (repo root) |
| Backend lint / format | `cd backend && uv run ruff check .` |
| Backend types | `cd backend && uv run mypy app` |
| Architecture test | `cd backend && uv run pytest tests/unit/test_import_boundaries.py -q` |
| Unit tests | `cd backend && uv run pytest tests/unit -q` |
| All tests | `cd backend && uv run pytest -q` |
| Single migration head | `cd backend && uv run alembic heads` |
| Apply migrations | `cd backend && uv run alembic upgrade head` |
| Run API | `cd backend && uv run uvicorn app.main:app --reload` |
| Export OpenAPI | `cd backend && uv run python -m scripts.export_openapi` |
| TS client | `make client` (add the target if missing and say so) |
| Frontend | `cd frontend && npm run lint && npm run build && npx vitest run` |
| E2E | `cd frontend && npx playwright test` |
| Compose valid | `docker compose config -q` |

On Windows PowerShell, older versions use `;` instead of `&&`. If a command is not defined in the Makefile or package scripts, say so and propose adding it.

---

## 10. Templates

### 10.1 PLAN
```
PLAN
Goal:
Phase: (must match Section 14)
Module(s):
Files to read:
Files to create/edit:       (each must exist in the planned structure)
Tests to write first:
Commands I will run:
Assumptions:
UNVERIFIED items:
Risks:
Out of scope:
```

### 10.2 REPORT
```
REPORT
Summary (2-4 sentences):
What changed (files):
Commands run and results (real output, trimmed):
Not run / could not verify:
Assumptions made:
Decisions needing human confirmation:
Known issues found (not fixed):
Next suggested task:
```

### 10.3 Self-review (answer Yes/No)
- [ ] Read every file before editing
- [ ] No invented APIs, flags, env vars, paths, columns (unverified items labelled)
- [ ] Diff touches only what the task needs; no unapproved dependency
- [ ] No placeholder logic passing as real; tests assert real behaviour; none skipped/weakened
- [ ] Architecture test green; only facade/events imported across modules
- [ ] No secrets, PII, or raw customer values in code, logs, fixtures, prompts
- [ ] SQL parameterised/validated; source access read-only
- [ ] New endpoints have authn/authz, pagination, error shape, audit per `AGENTS.md` §7.6, tenant isolation test
- [ ] LLM calls via gateway with structured output; versions recorded
- [ ] Generated files regenerated, not hand-edited
- [ ] Loading/empty/error states for new UI
- [ ] Docs updated (Section 14 status; `unearth-decisions.md` decisions/tables; `README.md` demo path/runbook)
- [ ] Every claim is backed by command output or `path:line`

### 10.4 BLOCKED
```
BLOCKED
What I was doing:
What I tried (with results):
What I need from you:
My recommended default:
```

### 10.5 Prompt the human can paste to start a task
```
Read `unearth-decisions.md`, `AGENTS.md` and `WORKFLOW.md` (Sections 0–4, 14 and the current phase).
Task: <one small task from the current phase>
Acceptance criteria: <how we know it is done>
Constraints: <anything special>
Follow the operating loop: restate, plan (wait for approval if >5 files or schema/API/dependency change), implement test-first, verify with real output, report.
```

---

## 11. Where documentation lives
No extra Markdown documents are created. The four root files own everything:
- `AGENTS.md` — golden rules, glossary, phases, backend/frontend/ML/LangGraph rules, UI design direction, task protocol, appendices.
- `WORKFLOW.md` — architecture (Sections 4, 6), per-file task tables (Section 5), cross-cutting standards (Section 8), verification commands (Section 9), templates (Section 10), status (Section 14).
- `unearth-decisions.md` — decisions D1–D34, approved dependencies, data model (Section 5), demo/ML datasets (Section 6), taxonomy (Section 7), numbers/formulas (Section 8), LLM/tools/policy (Section 9), change log.
- `README.md` — setup, commands, demo path and (Phase 6) runbook.
- `docs/results/` — script-generated metrics (not Markdown, never hand-typed).

## 12. Decision entries
All design decisions are numbered entries `D<n>` in `unearth-decisions.md` with a change-log line; no separate decision files are written. D2 maps the original 14 topic titles to `D<n>` IDs. New decisions follow the template in `AGENTS.md` Appendix B.

---

## 13. Quick DO / DON'T

| DO | DON'T |
|---|---|
| Read the file, then edit it | Edit from memory |
| Verify APIs in the installed version | Trust remembered signatures |
| Import other modules only via `facade` / `events` | Reach into another module's models or repo |
| Say `UNVERIFIED` / `NOT RUN` | Claim success without evidence |
| Return `unknown` when evidence is weak | Guess a meaning |
| Follow `AGENTS.md` §7.3 for SQL safety (D35c) | Format SQL strings |
| Follow `AGENTS.md` §7.4 for LLM input (D35a) | Send raw customer values |
| Regenerate generated files | Hand-edit generated files |
| Keep to the current phase | Build future features early |
| Split a module only with a measured reason | Split services "because microservices" |
| Update Section 14 and `unearth-decisions.md` | Leave decisions undocumented |
| Raise `NotImplementedError` in stubs | Return fake data |

---

## 14. Project status

**Current phase:** 0
**Last updated:** 2026-12-28 by opencode (documentation site, D37)

### Done
- 2026-12-24: Task 0.0 inspection — read all root Markdown files and key repo files (`main.py`, `core/config.py`, `pyproject.toml`, `.env.example`, `Makefile`, `scripts/check_structure.py`, `frontend/package.json`, `frontend/src/index.css`, `api/v1/health.py`, `.python-version`); confirmed clean tree on `main` at `4b9d8cf` before edits; compared repo state against Phase 0 and catalogued gaps.
- 2026-12-24: Removed the interim documentation directory and root status file per human instruction; consolidated status here (Section 14), decisions/data model in `unearth-decisions.md`, setup/commands in `README.md`, and script metrics in `docs/results/`.
- 2026-12-24: Audited `WORKFLOW.md`, `unearth-decisions.md`, `README.md`, and `scripts/check_structure.py` against the human-updated `AGENTS.md` (four root documents, `unearth-decisions.md` → `WORKFLOW.md` → `AGENTS.md` priority) and corrected all documentation references.
- 2026-12-24: Finalized frontend design decision (D15) and verified `@fontsource/schibsted-grotesk@5.3.1` and `@fontsource/spline-sans-mono@5.3.1` (both OFL-1.1) via `npm view`; root `frontend.md` is now authoritative (D34/D35).
- 2026-12-27: Documentation alignment complete on branch `docs/align-root-documents` — mapped historical decision numbers to `D<n>` IDs, added D16–D23 (D16–D20 accepted, D21–D23 proposed), recorded owner rulings as D24, replaced task 0.1 with a content check, reordered 0.16 before 0.15, applied the repo-root `.env` rule, and normalized root filename casing to `AGENTS.md` / `WORKFLOW.md`.
- 2026-12-27: Final technology decisions recorded on branch `docs/tech-decisions` — D21/D22 accepted, D25–D34 accepted (Procrastinate/PostgreSQL, no Redis, SeaweedFS, `@hey-api/openapi-ts@0.99.0` + TS `~6.0.2`, oxlint, `@xyflow/react` + `@dagrejs/dagre`, compiled rules, runtime security, supply chain, root `frontend.md` authority); D6 superseded by D25; D13/D24 amended by D30/D28; D15 designation superseded by D34.
- 2026-12-27: Documentation drift fixes on branch `docs/drift-fixes` — recorded D35 (LLM input, audit scope, SQL validation including `mcp_runtime`, Markdown cleanup) with canonical statements in `AGENTS.md` §7.3/§7.4/§7.6; deleted `frontend/README.md`, `contracts/README.md` (note moved into `README.md`), `backend/ml/README.md`, `backend/ml/datasets/sources.md`; added `.vs/` to `.gitignore`; switched `README.md` setup commands to `uv sync --locked` / `npm ci` (lockfiles `backend/uv.lock` and `frontend/package-lock.json` verified present).
- 2026-12-28: Recorded D37 (accepted) and built the static MkDocs Material site in `docsite/` with `mkdocs.yml`, `docsite/stylesheets/extra.css`, and `.github/workflows/docs.yml` (exact-pinned `mkdocs==1.6.1` / `mkdocs-material==9.7.6`, deploy to `gh-pages` on `main`); `mkdocs build --strict` passed.

### In progress (claimed by)
- (none)

### Next up (ordered)
1. Human confirmation on D23 before the first task that depends on it, and `unearth-decisions.md` §11 remaining inputs (Pagila/Chinook licences, LLM access); align `scripts/check_structure.py` with the accepted module-first layout (D1).
2. Tasks 0.1–0.17 (0.16 before 0.15, D24) — tooling config, settings, errors, logging/request context, DB base/session, app factory + health, Alembic, platform stubs, architecture test, unit tests, scripts, local infra, Makefile, frontend skeleton, CI, observability hook.
3. Phase 1 — Data in (backend only): `platform/jobs`, `identity`, `audit`, `sources`, `profiling`.

### Blockers / questions for the human
- `unearth-decisions.md` D1–D22, D24, and D25–D34 are accepted; D23 is proposed and needs owner confirmation before the first task that depends on it.
- D1 (module-first `app/modules/`) conflicts with the existing layered layout and `scripts/check_structure.py`; confirm before restructuring.
- `unearth-decisions.md` §11 remaining items: confirm Pagila/Chinook licences and LLM access (local Ollama vs hosted). Hand-labelling `demo/ground_truth.yaml` is the human's job in Phase 3.
- Do not start Phase N+1 until Phase N is marked complete here.

### Known issues (found, not fixed)
- `backend/pyproject.toml` targets `>=3.11` / `py311` while `backend/.python-version` is `3.12`, mypy targets `3.12`, and D5 requires `3.12`.
- `.env.example` lacks `UNEARTH_MASTER_KEY` and JWT/refresh secrets required by D3; `backend/app/core/config.py` uses plain `str`, not `SecretStr`.
- `Makefile` lacks `client`, `up`, `down`, `migrate`; `frontend/package.json` uses `oxlint` and has none of the Phase 2 design libraries; `frontend/src/index.css` is Vite template styling violating `AGENTS.md` §22.2–22.3.
- `backend/alembic/versions/` is empty; old migrations exist only in `backend/alembic-placeholder-backup/versions/`.
- `scripts/check_structure.py` expects stale paths (`frontend/src/app/App.tsx`, `infra/helm/archaeologist/Chart.yaml`) and the old layered `backend/app/*` layout + `arq_worker`, contradicting the accepted module-first layout (D1) and D25.
- Verification commands (`python scripts/check_structure.py --phase 0`, `uv run pytest -q`, `uv run ruff check .`, `uv run mypy app`, `uv run alembic heads`, `npm run build`, `docker compose config -q`) were NOT RUN during this documentation pass.

### Decisions pending
- D23 acceptance and `unearth-decisions.md` §11 remaining human inputs; new decisions recorded as `D<n>` entries in `unearth-decisions.md`.