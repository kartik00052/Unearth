<p align="center">
  <img src="docs/assets/gemini-svg.svg" alt="Unearth — Semantic Discovery &amp; Governance Platform for AI Agents" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/kartik00052/Unearth/actions/workflows/ci-backend.yml"><img src="https://github.com/kartik00052/Unearth/actions/workflows/ci-backend.yml/badge.svg" alt="Backend CI" /></a>
  <a href="https://github.com/kartik00052/Unearth/actions/workflows/ci-frontend.yml"><img src="https://github.com/kartik00052/Unearth/actions/workflows/ci-frontend.yml/badge.svg" alt="Frontend CI" /></a>
  <img src="https://img.shields.io/badge/status-Phase%200-0B7A63" alt="Status: Phase 0" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Node-22-5FA04E?logo=nodedotjs&logoColor=white" alt="Node 22" />
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 17" />
</p>

<p align="center">
  <b>Give AI agents safe, typed, read-only tools over databases nobody documented.</b>
</p>

<p align="center">
  <a href="#why-unearth">Why</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#safety-model">Safety</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#documentation">Docs</a>
</p>

---

Unearth turns an undocumented legacy database, or a folder of CSV exports, into a **versioned, tested, permissioned semantic contract** for AI agents, and re-validates that contract when the data changes.

> [!IMPORTANT]
> **Phase 0: foundations.** No pipeline feature is implemented yet. Today the repo holds the design documents, a FastAPI app with a health endpoint, a React + Vite starter, and CI. Unless marked otherwise, everything below describes the **target design**.

## Why Unearth

| The problem | Unearth's approach |
|---|---|
| Columns like `cst_st_cd` with no documentation | Infer meaning with evidence and confidence, then ask a human |
| Free-form text-to-SQL guesses joins and meanings | Agents call compiled, typed, `SELECT`-only tools |
| Agents can see more than they should | Row and column allow, mask and deny policies |
| Schemas and data change silently | Drift detection marks affected tools unsafe |

**It is not** a general chatbot. It never writes to customer databases and never runs free-form SQL from agents.

## How it works

<p align="center">
  <img src="docs/assets/pipeline-flow.svg" alt="Animated target pipeline: connect, profile, infer, review, compile, serve, with a drift loop back to review" width="100%" />
</p>

1. **Connect** a read-only PostgreSQL, MySQL or SQL Server source, or upload CSV / Excel files.
2. **Profile** columns, relationships and statistics, and detect PII with Presidio.
3. **Infer** meaning in a cascade: rules, then a small CPU classifier, then an LLM for ambiguous columns only.
4. **Review** the raw data layer, the evidence and the proposed meaning side by side.
5. **Compile** approved meaning into typed tools inside a signed contract bundle.
6. **Serve** them through `mcp_runtime`, and send drifted tools back for re-approval.

### Inputs and outputs

| You provide | You get |
|---|---|
| Read-only database connection, or CSV / Excel files | Data dictionary with meanings, evidence and calibrated confidence |
| Optional PDF manuals and glossary | MCP server and REST API with typed, tested, read-only tools |
| Optional business questions | Eval suite with pass rates |
| Optional role and permission matrix | Policy files and an automated permission tester |
| | Discovery reports, security review, drift dashboard and lineage graph |

## Architecture

A **modular monolith first**, with boundaries strict enough to split into services later.

```mermaid
flowchart TB
    subgraph Client["Frontend: React 19 + TypeScript + oxlint"]
        UI["Decode / Profile / Tools / Drift / Lineage"]
    end

    subgraph API["Backend control plane: FastAPI, sync def"]
        direction LR
        M1["identity / audit"]
        M2["sources / profiling"]
        M3["semantics / policy"]
        M4["tools / evals / drift / lineage / reports"]
    end

    subgraph Infra["Shared infrastructure"]
        PG[("PostgreSQL 17<br/>schema per module + RLS<br/>Procrastinate queue + outbox")]
        S3[("SeaweedFS, S3 API<br/>uploads and bundles")]
    end

    MCP["mcp_runtime<br/>customer-side, or hosted for CSV"]

    UI -->|"typed client via @hey-api/openapi-ts"| API
    API --> PG
    API --> S3
    S3 -->|"signed bundle + status.json"| MCP
    PG -. "Procrastinate worker" .-> M2
```

**Boundary rules**

- Modules talk only through `facade.py` and `events.py`, with no cross-module foreign keys or joins.
- Background jobs run on Procrastinate over PostgreSQL, so there is no Redis.
- `mcp_runtime` imports nothing from `app.modules` and never touches the metadata database.
- `backend/ml` trains offline; the API only loads versioned artifacts.

<details>
<summary><b>Tool call path at runtime</b></summary>

```mermaid
sequenceDiagram
    participant A as AI agent
    participant R as mcp_runtime
    participant D as Data source
    A->>R: call typed tool
    R->>R: verify signature, expiry, replay
    R->>R: validate inputs, apply policy
    alt invalid, expired, unsafe or denied
        R-->>A: refuse (fail closed)
    else allowed
        R->>R: validate SQL with sqlglot
        R->>D: bound, read-only SELECT
        D-->>R: rows
        R->>R: mask locally
        R-->>A: typed result
    end
```

</details>

<details>
<summary><b>Tool lifecycle</b></summary>

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> approved: human review
    approved --> unsafe: drift affects tool
    unsafe --> approved: re-approved
    approved --> retired
    retired --> [*]
```

</details>

## Safety model

| Guarantee (design) | How it is enforced |
|---|---|
| Source access is read-only | Dedicated read-only role, statement timeouts, row limits |
| Only safe SQL runs | `sqlglot` validation at compile time and again before execution |
| LLMs see minimal data | Statistics only by default; up to 5 masked values per non-PII column, with audited per-source opt-in |
| Source content is untrusted | Column names, values and comments are never treated as instructions |
| Bundles cannot be silently altered | Ed25519 signatures with `key_id`, expiring status manifest, replay protection |
| Actions are traceable | Audit records hold metadata only, never values |

## Tech stack

| Layer | Choice |
|---|---|
| API and data | Python 3.12, FastAPI, SQLAlchemy 2 (sync), `psycopg` 3, Pydantic v2, Alembic |
| Jobs and storage | Procrastinate, PostgreSQL 17, SeaweedFS, DuckDB (one isolated file per upload) |
| Inference | Rules, PyTorch (CPU), LangGraph, LiteLLM, Ollama for development |
| Privacy and policy | Presidio, `sqlglot`, compiled policy rules, Ed25519 |
| Frontend | React, TypeScript, Vite, TanStack Query, Tailwind, shadcn/ui, React Flow |
| Supply chain | Locked installs; new releases must be 14 days old unless they fix security issues |

This is the chosen stack; many of these are not installed yet.

## Quick start

**Prerequisites:** [uv](https://docs.astral.sh/uv/) and Node.js 22+.

```bash
git clone https://github.com/kartik00052/Unearth.git
cd Unearth
```

Run the backend:

```bash
cd backend
uv sync --locked
uv run uvicorn app.main:app --reload
# http://127.0.0.1:8000/api/v1/health  ->  {"status":"ok"}
# http://127.0.0.1:8000/docs           ->  API docs
```

In a second terminal, from the repo root, run the frontend:

```bash
cd frontend
npm ci
npm run dev
```

PostgreSQL and SeaweedFS are not needed for the health endpoint. `docker-compose.yml` is still an empty placeholder. When you configure settings, copy `.env.example` to `.env` in the repo root, and never commit it.

### Developer commands

| Task | Command |
|---|---|
| Tests | `make test` |
| Lint | `make lint` |
| Type check | `make typecheck` |
| Regenerate OpenAPI | `make openapi` |
| Frontend checks | `cd frontend && npm run lint && npm run build` |

No `make`? Run `uv run pytest -q`, `uv run ruff check .`, `uv run mypy app` or `uv run python -m scripts.export_openapi` from `backend/`.

## Repository map

```text
Unearth/
├── backend/
│   ├── app/            # FastAPI control plane
│   ├── mcp_runtime/    # customer-side tool server
│   ├── ml/             # offline training
│   └── tests/
├── frontend/           # React + TypeScript
├── contracts/          # generated openapi.json (do not hand-edit)
├── docs/assets/        # README graphics
├── scripts/            # structure checks
├── AGENTS.md           # rules for contributors and coding agents
├── WORKFLOW.md         # build plan and status
├── frontend.md         # frontend specification
└── unearth-decisions.md
```

`backend/app/` still uses a layered layout with many placeholder files. The accepted target is `app/modules/<module>/`.

## Roadmap

| Phase | Focus | Status |
|:---:|---|---|
| 0 | Foundations | 🟡 In progress |
| 1 | Data in: connect, upload, profile | ⚪ Planned |
| 2 | First screens | ⚪ Planned |
| 3 | Meaning inference and review | ⚪ Planned |
| 4 | Tools, policy, MCP | ⚪ Planned |
| 5 | Evals, drift, lineage | ⚪ Planned |
| 6 | Production readiness | ⚪ Planned |
| 7 | Modular monolith to microservices | ⚪ Planned |

Live status is in [`WORKFLOW.md`](WORKFLOW.md), Section 14.

## Documentation

| Read this | For |
|---|---|
| [Documentation site](https://kartik00052.github.io/Unearth/) | Overview |
| [`WORKFLOW.md`](WORKFLOW.md) | Phases, tasks, current status, known issues |
| [`unearth-decisions.md`](unearth-decisions.md) | Architecture decisions and data model |
| [`AGENTS.md`](AGENTS.md) | Engineering rules and domain glossary |
| [`frontend.md`](frontend.md) | UI specification |

## Contributing

Read [`AGENTS.md`](AGENTS.md) first, pick a task from [`WORKFLOW.md`](WORKFLOW.md), keep the change small, add tests, and run the checks above before opening a pull request.

## License

No license file has been added yet, so reuse rights are not granted.

<p align="center"><a href="#why-unearth">⬆ Back to top</a></p>