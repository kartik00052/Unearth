<div align="center">

<img src="docs/assets/unearth-banner.svg" alt="Unearth — Semantic Discovery and Governance Platform for AI Agents" width="100%" />

<br />

<p>
  <strong>Turn undocumented legacy databases into versioned, tested, permissioned semantic contracts for AI agents.</strong>
</p>

<p>
  <a href="WORKFLOW.md"><img src="https://img.shields.io/badge/status-Phase_0_(Foundations)-0B7A63?style=flat-square" alt="Phase 0" /></a>
  <img src="https://img.shields.io/badge/python-3.12-1B2A28?style=flat-square" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/node-22+-1B2A28?style=flat-square" alt="Node 22+" />
  <img src="https://img.shields.io/badge/postgres-17-34567A?style=flat-square" alt="PostgreSQL 17" />
  <img src="https://img.shields.io/badge/storage-SeaweedFS_(S3)-1B2A28?style=flat-square" alt="SeaweedFS" />
  <img src="https://img.shields.io/badge/queue-Procrastinate-1B2A28?style=flat-square" alt="Procrastinate" />
</p>

<p>
  <a href="#end-to-end-pipeline">Pipeline</a> &nbsp;&bull;&nbsp;
  <a href="#generated-contracts">Contracts</a> &nbsp;&bull;&nbsp;
  <a href="#local-development">Local Setup</a> &nbsp;&bull;&nbsp;
  <a href="https://kartik00052.github.io/Unearth/">Docs</a>
</p>

</div>

---

## Why Unearth Exists

Connecting an AI agent directly to a legacy database full of cryptic columns like `CUST_ST_CD` or `ORD_TYP` creates three immediate problems: the agent guesses column meanings, generates unsafe free-form SQL, and keeps giving wrong answers silently when schemas or data drift.

**Unearth** sits between undocumented data and AI agents as a read-only discovery, review, and governance layer. It profiles your data, proposes plain-English meanings backed by concrete evidence, lets humans approve them in a fast keyboard-driven **Decode** view, compiles typed `SELECT`-only tools, and pauses drifted tools automatically.

> **What Unearth is NOT:** a general chatbot, a "chat with your data" UI, a write path to customer databases, or an execution engine for free-form unvalidated SQL.

---

## End-to-End Pipeline

```mermaid
flowchart LR
    A[("Read-Only DB\nor CSV / Excel")] --> B["1. Sources & Ingestion\nSeaweedFS + DuckDB"]
    B --> C["2. Profiling\nStats, FKs, Presidio PII"]
    C --> D["3. Inference Cascade\nRules → PyTorch CPU\n→ Masked LiteLLM + LangGraph"]
    D --> E["4. Decode Review UI\nRaw vs Meaning + Evidence"]
    E --> F["5. Tools & Policy\nsqlglot SELECT templates\nEd25519 Signed Bundle"]
    F --> G["6. mcp_runtime\nExpiring status.json\nFail closed + Local masking"]
    F --> H["7. Drift & Lineage\nPSI / KS / Embeddings\nNetworkX Impact Analysis"]
    H -. "Marks drifted tools\nunsafe" .-> G
```

## Generated contracts

`contracts/openapi.json` — the OpenAPI schema exported from the FastAPI app. **Generated file — do not edit by hand.** Regenerate it with `make openapi` (or `cd backend && uv run python -m scripts.export_openapi`).

## Local development

Prerequisites: [uv](https://docs.astral.sh/uv/) and Node.js 22 or newer. PostgreSQL 17 and SeaweedFS (S3 API) are **planned** local services until `docker-compose.yml` is populated; no Redis server or MinIO server (D25–D26).

The `Makefile` wraps common backend tasks (`make test`, `make lint`, `make typecheck`, `make openapi`). On Windows PowerShell run the equivalent commands directly:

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

Copy `.env.example` to `.env` in the repository root and adjust values before starting the API. Settings load `.env` from the repository root regardless of the working directory (D24).

Lockfiles are committed with hashes; CI uses `uv sync --locked` and `npm ci` (D33). Do not adopt a release younger than 14 days unless it is a security fix (D33).
