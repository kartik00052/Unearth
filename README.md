<p align="center">
  <img src="docs/assets/gemini-svg.svg" alt="Unearth - Semantic Discovery &amp; Governance Platform for AI Agents" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/kartik00052/Unearth/actions/workflows/ci-backend.yml"><img src="https://github.com/kartik00052/Unearth/actions/workflows/ci-backend.yml/badge.svg" alt="Backend CI" /></a>
  <a href="https://github.com/kartik00052/Unearth/actions/workflows/ci-frontend.yml"><img src="https://github.com/kartik00052/Unearth/actions/workflows/ci-frontend.yml/badge.svg" alt="Frontend CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Node-22-5FA04E?logo=nodedotjs&logoColor=white" alt="Node 22" />
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 17" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-0B7A63.svg" alt="Apache License 2.0" /></a>
</p>

<p align="center">
  <b>Give AI agents safe, typed, read-only tools over databases nobody documented.</b>
</p>

---

Unearth turns an undocumented legacy database, or a folder of CSV exports, into a **versioned, tested, permissioned semantic contract** for AI agents, and re-validates that contract when the data changes.

> **Vertical slice (D38) implemented.** This README documents the working local-first slice and the verified commands; deferred items are listed explicitly.

## Working vertical slice

| Area | Implemented now |
|---|---|
| Backend | FastAPI (`/api/v1/*`), Alembic (`001_init`, `002_tool_catalog_columns`), PostgreSQL 17 metadata + read-only legacy demo, DuckDB CSV profiling, Presidio PII detection, Ollama ODCS v3.2 proposal with deterministic labeled fallback when Ollama is offline (no raw PII to LLM), HITL approval, parameterized `SELECT`-only tool compiler (rejects `SELECT *`), `sqlglot` AST + `EXPLAIN` + read-only role enforcement, default-deny policy, drift circuit breaker (`column_type_changed` marks tools `unsafe`), append-only metadata-only `audit_log` |
| MCP | Streamable HTTP MCP at `/mcp` using `mcp==2.4.0` `MCPServer` (`mcp.server.mcpserver`, not FastMCP), Bearer JWT request-context auth, compiled approved-tool registration (deduped by name), `mcp.tool_call` audit records |
| Frontend | D36 workbench: Home attention queue, Login, Sources, CSV Upload, Profile, Review/Decode (`J/K/A/E/X/?`), Tools (`Try it`, SQL template, MCP config), Policies matrix/tester, Drift, Lineage (explicit "not in this slice"), Audit. Generated API client via `@hey-api/openapi-ts@0.99.0` (`openapi-ts`) |

## What is deferred (not implemented)

Redis/MinIO server, SeaweedFS signed bundles/`status.json`, Procrastinate/outbox bus, PyTorch 25-label classifier, PDF/glossary ingestion, NetworkX lineage UI, Helm/Locust, 3D/GSAP/Lenis, Playwright/axe visual QA suite, live Ollama smoke.

## Safety model (implemented slice)

| Guarantee | How |
|---|---|
| Read-only source access | Dedicated read-only role + `EXPLAIN`/AST checks; no writes to customer DBs |
| Only safe SQL runs | Parameterized `SELECT`-only compiler; rejects `SELECT *`; `sqlglot` validation and read-only execution path |
| LLM boundary | Stats-only/profile evidence to proposal path; deterministic fallback when Ollama unavailable; no LLM in SQL enforcement path |
| Access control | JWT auth + roles (`viewer`, `reviewer`, `admin`), tenant scoping, default-deny policies |
| Audit | Append-only metadata-only audit records (no raw customer values) |
| Drift safety | Schema/type drift marks affected tools `unsafe` until re-approved/recompiled |

## Quick start (local, verified commands)

**Prerequisites:** [uv](https://docs.astral.sh/uv/), Node.js 22+, Docker.

```powershell
git clone https://github.com/kartik00052/Unearth.git
cd Unearth
docker compose up -d --wait postgres
```

Backend (PowerShell):

```powershell
cd backend
uv sync --locked --python 3.12
$env:DATABASE_URL='postgresql+psycopg://unearth:unearth@localhost:5433/unearth'
$env:READ_ONLY_DATABASE_URL='postgresql+psycopg://unearth_ro:unearth_ro@localhost:5433/legacy_demo'
$env:UNEARTH_MASTER_KEY='local-development-master-key-0123456789'
$env:JWT_SECRET='local-development-jwt-secret-0123456789'
$env:PYTHONPATH='.'
uv run alembic upgrade head
uv run python -m scripts.seed_demo
uv run uvicorn app.main:app --reload
```

Frontend (new terminal, repo root):

```powershell
cd frontend
npm ci
npm run generate:client
npm run dev
```

Local URLs: API `http://127.0.0.1:8000/api/v1/health`, docs `http://127.0.0.1:8000/docs`, MCP `http://127.0.0.1:8000/mcp`, frontend Vite dev server (printed by Vite).

Demo users (from `backend/scripts/seed_demo.py`): `viewer@unearth.local` / `viewer-pass`, `reviewer@unearth.local` / `reviewer-pass`, `admin@unearth.local` / `admin-pass`.

## Developer commands

| Task | Command |
|---|---|
| Backend tests | `cd backend; uv run pytest -q` |
| Backend lint | `cd backend; uv run ruff check .` |
| Backend typecheck | `cd backend; uv run mypy app mcp_runtime` |
| Export OpenAPI | `cd backend; uv run python -m scripts.export_openapi` |
| Frontend lint/build/test | `cd frontend; npm run lint; npm run build; npm test` |
| Regenerate TS client | `cd frontend; npm run generate:client` |

## Repository map

```text
Unearth/
├── backend/            # FastAPI app, services, Alembic, tests, MCP runtime
├── frontend/           # D36 React workbench (Vite + TS + Tailwind v4)
├── contracts/          # generated openapi.json (do not hand-edit)
├── docs/               # assets/results
├── docsite/            # MkDocs source (D37)
├── infra/postgres/     # local init SQL (read-only role + legacy demo DB)
├── AGENTS.md WORKFLOW.md unearth-decisions.md frontend.md README.md
```

## Documentation

| Read this | For |
|---|---|
| [`WORKFLOW.md`](WORKFLOW.md) | Build status and verified outputs |
| [`unearth-decisions.md`](unearth-decisions.md) | Decisions D1-D38 and change log |
| [`AGENTS.md`](AGENTS.md) | Engineering rules |
| [`frontend.md`](frontend.md) | D36 frontend spec |

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).
