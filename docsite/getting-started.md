# Getting Started

Local setup for developing Unearth. Prerequisites: [uv](https://docs.astral.sh/uv/), Node.js 22+, and (for the full stack) Docker Compose with PostgreSQL 17 and SeaweedFS.

!!! note "What works today"
    Phase 0 is in progress. The backend health endpoint and frontend skeleton run locally without Postgres or SeaweedFS; database-backed features arrive in Phase 1. The commands below match [`README.md`](https://github.com/kartik00052/Unearth/blob/main/README.md) and `AGENTS.md` §15.

---

## 1. Clone the repository

=== "Linux / macOS"

    ```bash
    git clone https://github.com/kartik00052/Unearth.git
    cd Unearth
    ```

=== "Windows PowerShell"

    ```powershell
    git clone https://github.com/kartik00052/Unearth.git
    cd Unearth
    ```

---

## 2. Backend

=== "Linux / macOS"

    ```bash
    cd backend
    uv sync --locked
    uv run uvicorn app.main:app --reload
    ```

=== "Windows PowerShell"

    ```powershell
    cd backend
    uv sync --locked
    uv run uvicorn app.main:app --reload
    ```

Check the health endpoint:

```text
http://127.0.0.1:8000/api/v1/health  ->  {"status":"ok"}
http://127.0.0.1:8000/docs           ->  interactive API docs
```

Copy `.env.example` to `.env` in the **repository root** when you configure settings, and never commit it. Settings load `.env` from the repo root regardless of the working directory (D24d).

!!! info "Configuration drift during Phase 0"
    `backend/app/core/config.py` and `.env.example` still contain interim `REDIS_URL` / `MINIO_*` names. Per D25 and D26, Redis is removed and the MinIO server is replaced by SeaweedFS (S3 API); those names are scheduled to change in a later code task. Do not invent new env variable names — check `core/config.py` and `.env.example` in your checkout.

---

## 3. Frontend

In a second terminal, from the repository root:

=== "Linux / macOS"

    ```bash
    cd frontend
    npm ci
    npm run dev
    ```

=== "Windows PowerShell"

    ```powershell
    cd frontend
    npm ci
    npm run dev
    ```

`npm ci` uses the committed `frontend/package-lock.json` (D33).

---

## 4. Local infrastructure (planned for Phase 1)

The target development stack is **PostgreSQL 17** (metadata, row-level security, Procrastinate queue and transactional outbox) plus **SeaweedFS** (object store via S3 API; D25, D26). There is no Redis and no standalone MinIO server in the target design.

```bash
docker compose up -d
docker compose config -q
```

!!! warning "Planned"
    `docker-compose.yml` is not yet populated with the Postgres 17 and SeaweedFS services. `docker compose config -q` is a Phase 0 acceptance check; until the Compose file is updated, the health endpoint works without these services.

---

## Verification commands

From the repository root (Windows PowerShell uses `;` to chain commands):

| Check | Command |
|---|---|
| Structure vs. plan | `python scripts/check_structure.py --phase 0` |
| Backend lint | `cd backend; uv run ruff check .` |
| Backend types | `cd backend; uv run mypy app` |
| Backend unit tests | `cd backend; uv run pytest tests/unit -q` |
| Migrations, single head | `cd backend; uv run alembic heads` |
| Import sanity | `cd backend; uv run python -c "import app.main"` |
| Frontend lint | `cd frontend; npm run lint` |
| Frontend build + types | `cd frontend; npm run build` |
| Compose valid | `docker compose config -q` |

`Makefile` currently provides `test`, `lint`, `typecheck` and `openapi`; see `AGENTS.md` §15 for the full target command table.
