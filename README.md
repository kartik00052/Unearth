# Unearth

**Unearth undocumented databases and turn them into secure, tested tools for AI agents.**

Unearth is intended to profile data sources, infer business meaning with supporting
evidence, generate controlled business tools, and monitor changes that may affect
their correctness. See `WORKFLOW.md` Section 14 for the current phase and status.

## Applications

- `backend/` — FastAPI application and domain services.
- `frontend/` — React and TypeScript dashboard.
- `backend/ml/` — model training and evaluation.
- `backend/mcp_runtime/` — MCP tool runtime.
- Root `.md` files — the four project documents: `AGENTS.md` (rules, UI design direction, task protocol), `WORKFLOW.md` (build order, architecture, status in Section 14), `unearth-decisions.md` (decisions, approved dependencies, data model in Section 5, demo datasets in Section 6), `README.md` (setup and commands; runbook and demo-script sections are added when built). Approved Markdown exception: root `frontend.md` (D34, authoritative frontend spec).
- `demo/` — demonstration datasets and scripts.
- `docs/results/` — script-generated metrics (not Markdown, never hand-typed).

## Generated contracts

`contracts/openapi.json` — the OpenAPI schema exported from the FastAPI app. **Generated file — do not edit by hand.** Regenerate it with `make openapi` (or `cd backend && uv run python -m scripts.export_openapi`).

## Development status

Early development. Features are added incrementally.

## Local development

Prerequisites: [uv](https://docs.astral.sh/uv/) and Node.js 22 or newer.
PostgreSQL 17 and SeaweedFS (S3 API) are **planned** local services until `docker-compose.yml` exists; no Redis server or MinIO server (D25–D26).

The `Makefile` wraps the common backend tasks (`make test`, `make lint`,
`make typecheck`, `make openapi`). `make` is optional; on Windows run the
equivalent commands directly:

```powershell
# Backend (run from backend/)
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run mypy app
uv run alembic heads
uv run python -m scripts.export_openapi
uv run uvicorn app.main:app --reload

# Frontend (run from frontend/)
npm ci
npm run build
```

Configuration is read from environment variables. Copy `.env.example` to `.env`
in the repository root and adjust the values before starting the API. Settings
load `.env` from the repository root regardless of the working directory (D24).

Lockfiles are committed with hashes; CI uses `uv sync --locked` and `npm ci` (D33).
Do not adopt a release younger than 14 days unless it is a security fix (D33).
