# Getting Started

Local setup for developing the Unearth D38 vertical slice.

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- Node.js 22+
- Docker (for local PostgreSQL 17)

## 1. Clone

```powershell
git clone https://github.com/kartik00052/Unearth.git
cd Unearth
```

## 2. Start local Postgres

```powershell
docker compose up -d --wait postgres
```

Compose starts `postgres:17.11` on host port `5433` and runs `infra/postgres/init.sql` to create the `unearth_ro` role and `legacy_demo` database.

## 3. Backend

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

Check:

```text
http://127.0.0.1:8000/api/v1/health  ->  {"status":"ok"}
http://127.0.0.1:8000/docs           ->  API docs
http://127.0.0.1:8000/mcp            ->  Streamable HTTP MCP endpoint
```

For a real `.env`, copy `.env.example` to `.env` in the repository root and replace placeholder secrets. Settings fail fast when required secrets are missing.

## 4. Frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run generate:client
npm run dev
```

`npm run generate:client` uses `@hey-api/openapi-ts` (`openapi-ts`) and writes `frontend/src/api/generated/`.

## 5. Demo login

Seeded by `backend/scripts/seed_demo.py`:

- `viewer@unearth.local` / `viewer-pass`
- `reviewer@unearth.local` / `reviewer-pass`
- `admin@unearth.local` / `admin-pass`

## Verification commands

| Check | Command |
|---|---|
| Backend lint | `cd backend; uv run ruff check .` |
| Backend types | `cd backend; uv run mypy app mcp_runtime` |
| Backend tests | `cd backend; uv run pytest -q` |
| OpenAPI export | `cd backend; uv run python -m scripts.export_openapi` |
| Frontend lint | `cd frontend; npm run lint` |
| Frontend build | `cd frontend; npm run build` |
| Frontend tests | `cd frontend; npm test` |

## Current scope notes

- Local-first D38 slice only: no Redis/MinIO/SeaweedFS bundles, no Procrastinate/outbox, no PyTorch 25-label classifier, no PDF/glossary ingestion, no NetworkX lineage UI, no Helm.
- Ollama is optional; semantic proposals fall back to a deterministic labeled proposal when Ollama is unavailable.
