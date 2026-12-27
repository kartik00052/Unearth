<p align="center">
  <img src="docs/assets/gemini-svg.svg" alt="Unearth — Semantic Discovery &amp; Governance Platform for AI Agents" width="100%" />
</p>

<p align="center">
  <code>Phase 0</code> <code>In active development</code> <code>Python 3.12</code> <code>Node 22</code> <code>PostgreSQL 17</code>
</p>

Unearth turns an undocumented legacy database or a folder of CSV exports into a versioned, tested, permissioned semantic contract for AI agents, and re-validates that contract whenever the data changes. It profiles sources, infers business meaning with concrete evidence, compiles typed read-only tools, enforces row and column policy, and watches for drift. It is **not** a general chatbot, never writes to customer databases, and never runs free-form SQL from agents.

> **Status:** Phase 0 — foundations. All diagrams and outputs below describe the target architecture; no pipeline feature is implemented yet. See `WORKFLOW.md` Section 14 for exact status and `unearth-decisions.md` for accepted decisions (D1–D35).

## System architecture and end-to-end pipeline

### Core pipeline

```mermaid
flowchart LR
  subgraph IN["Inputs"]
    DB["Read-only SQL<br/>Postgres / MySQL / SQL Server"]
    FILE["CSV / Excel uploads"]
  end
  subgraph LAND["Landing"]
    SW["SeaweedFS (S3 API)<br/>originals and signed bundles"]
    DUCK["DuckDB<br/>isolated per-upload file"]
  end
  PROF["Profiling<br/>stats and Presidio PII<br/>read-only role"]
  INFER["Cascaded inference<br/>rules, PyTorch CPU MLP,<br/>MaskedPayload LiteLLM + LangGraph"]
  DECODE["Decode review UI<br/>raw layer, evidence, meaning layer"]
  COMPILE["Compiled SELECT-only tools<br/>sqlglot at compile and pre-exec<br/>Ed25519 signed bundle"]
  RUNTIME["mcp_runtime<br/>expiring status manifest, fail closed,<br/>local masking, CSV hosted by Unearth"]
  DRIFT["Drift and lineage<br/>PSI, KS, embeddings, NetworkX<br/>affected tools marked unsafe"]

  DB --> PROF
  FILE --> SW --> DUCK --> PROF
  PROF --> INFER --> DECODE --> COMPILE --> RUNTIME
  COMPILE --> DRIFT
  RUNTIME --> DRIFT
  DRIFT -. re-approve .-> DECODE
```

Inference cascades from rules to a small CPU classifier to the LLM only for ambiguous columns, then to a human reviewer. LLM input is statistics-only by default; up to five masked values per non-PII column require a per-source audited opt-in (D35a). Every request returning customer-derived data, every tool call, every approval, and every policy change is audited with metadata only, never values (D35b).

### Modular monolith boundary

```mermaid
flowchart TB
  FE["frontend/ (React + TypeScript)"] --> API["API replicas<br/>FastAPI sync def routes"]
  API --> MOD
  W["Worker<br/>Procrastinate on PostgreSQL"] --> MOD
  MOD["app.modules/&lt;module&gt;<br/>facade.py and events.py are the only public surfaces"]
  MOD --> PG["PostgreSQL 17<br/>schema per module plus platform<br/>RLS via app.tenant_id<br/>platform.outbox_events"]
  MOD --> SW["SeaweedFS (S3 API)"]
  PG --> W
  subgraph STANDALONE["Outside the metadata boundary"]
    RT["mcp_runtime<br/>loads signed bundle only<br/>no app.modules import, no metadata DB"]
    ML["backend/ml<br/>offline training; API loads versioned artifacts"]
  end
  SW --> RT
```

Modules communicate only through `facade.py` and `events.py`, with no cross-module foreign keys or joins (D1, D21). Background work runs in Procrastinate workers on PostgreSQL; Redis is removed (D25).

## Inputs and outputs

| Inputs | Outputs |
|---|---|
| Read-only database connection (PostgreSQL, MySQL, SQL Server) | Data dictionary with plain-English meanings, evidence, and calibrated confidence |
| Uploaded CSV / Excel files | Generated MCP server and REST API with typed, read-only, tested tools |
| Optional PDF manuals | Permission policy files and an automated permission tester |
| Optional business questions | Eval suite with pass rates |
| Optional role and permission matrix | Discovery and security-review reports |
| Optional glossary | Drift dashboard with alerts and tool status, plus lineage graph and impact analysis |

All outputs are planned for later phases; none are delivered in Phase 0.

## Tech stack

| Area | Choice |
|---|---|
| Runtimes | Python 3.12, PostgreSQL 17, Node 22, `uv`, `npm` (D5) |
| API and DB | FastAPI sync `def` routes, SQLAlchemy 2.x sync sessions, `psycopg` 3, Pydantic v2, Alembic (D5, D18) |
| Queue | Procrastinate on PostgreSQL behind `JobQueue`; no Redis (D25) |
| Storage | SeaweedFS via S3 API and the `minio` Python client; isolated per-upload DuckDB files; no MinIO server (D20, D26) |
| Inference | Rules, small PyTorch CPU classifier, LangGraph inference workflow, LiteLLM, local Ollama in dev (D31); exact `litellm` pin, never `1.82.7` or `1.82.8` (D33) |
| Privacy and SQL safety | Presidio PII detection, `MaskedPayload` stats-only LLM input (D35a), `sqlglot` validation of all tool SQL at compile time and before execution including `mcp_runtime` (D35c) |
| Policy and runtime | Compiled allow/mask/deny rules in a signed Ed25519 + `key_id` contract bundle with expiring status manifest, replay protection, and fail-closed behaviour; OpenFGA deferred (D22, D30, D32) |
| Frontend | React, TypeScript, Vite, TanStack Query, Tailwind, shadcn/ui, `@hey-api/openapi-ts@0.99.0` (D27), `oxlint` (D28), `@xyflow/react` + `@dagrejs/dagre` (D29) |
| Supply chain | Hashed `uv.lock` and `package-lock.json`, `uv sync --locked`, `npm ci`, no release younger than 14 days unless a security fix (D33) |

## Repository map

Target layout under accepted D1; `backend/app/` still uses the older layered layout and `scripts/check_structure.py` still encodes it (tracked in `WORKFLOW.md` Section 14).

```text
Unearth/
├── AGENTS.md  WORKFLOW.md  unearth-decisions.md  README.md  frontend.md
├── Makefile  docker-compose.yml  .env.example
├── .github/workflows/        # ci-backend.yml, ci-frontend.yml (evals-gate.yml, release.yml planned)
├── contracts/                # generated openapi.json (semantic-contract.schema.json planned)
├── docs/assets/              # documentation assets
├── docs/results/             # script-generated metrics (not Markdown, never hand-typed)
├── demo/                     # uglify_schema.py, inject_drift.py, ground_truth.yaml, sample_questions.yaml, csv/
├── infra/                    # docker/, postgres/, seaweedfs/, otel/, prometheus/, grafana/, k8s/, helm/unearth/
├── scripts/                  # check_structure.py
├── backend/
│   ├── app/                  # main.py, core/, db/, platform/, modules/<module>/
│   ├── ml/                   # offline training code, not imported by the API
│   ├── mcp_runtime/          # the server customers run
│   ├── scripts/              # export_openapi.py, seed_demo.py
│   └── alembic/  tests/ (unit, integration, e2e, fixtures)
└── frontend/
    └── src/                  # app/, api/generated/, features/, components/, hooks/, lib/, types/
```

`frontend.md` is the approved root Markdown exception and the authoritative frontend spec (D34, D35). `contracts/openapi.json` is generated by `make openapi` (or `cd backend && uv run python -m scripts.export_openapi`); never edit generated files by hand.

## Local development

Prerequisites: [uv](https://docs.astral.sh/uv/) and Node.js 22 or newer. PostgreSQL 17 and SeaweedFS (S3 API) are planned local services; `docker-compose.yml` is currently an empty placeholder and `.env.example` still carries legacy `REDIS_URL` and `MINIO_*` keys (tracked in `WORKFLOW.md` Section 14).

The `Makefile` wraps common backend tasks (`make test`, `make lint`, `make typecheck`, `make openapi`). On Windows PowerShell run the equivalent commands directly:

```powershell
# Backend (from backend/)
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run mypy app
uv run alembic heads
uv run python -m scripts.export_openapi
uv run uvicorn app.main:app --reload

# Frontend (from frontend/)
npm ci
npm run build
npm run lint
```

Copy `.env.example` to `.env` in the repository root and adjust values before starting the API. Settings load `.env` from the repository root regardless of the working directory (D24). Never commit `.env` or real secrets.

## Documentation

- [Documentation site](https://kartik00052.github.io/Unearth/)
- `WORKFLOW.md` Section 14 — current status, next tasks, known issues
- `unearth-decisions.md` — accepted and proposed decisions (D1–D35), data model, demo datasets
- `AGENTS.md` — rules, domain glossary, backend and frontend design direction, task protocol
- `frontend.md` — authoritative frontend specification (D34)
