# Roadmap & Phase Status

This page tracks the implemented D38 vertical slice and the remaining deferred work. Source of truth for status: [`WORKFLOW.md` §14](https://github.com/kartik00052/Unearth/blob/main/WORKFLOW.md).

## Current status

- **Implemented (D38 vertical slice):** backend FastAPI + Alembic + Postgres read-only profiling/PII + Ollama ODCS proposal with deterministic fallback + HITL approval + compiled parameterized `SELECT`-only tools + `sqlglot`/EXPLAIN/read-only enforcement + default-deny policy + drift circuit breaker + append-only metadata-only audit + Streamable HTTP MCP (`/mcp`, `mcp==2.4.0` `MCPServer`) + D36 frontend workbench.
- **Verified (real):** backend `ruff`/`mypy`/`pytest` (15 passed) and frontend `lint`/`build`/`test` (4 passed); MCP smoke initialize/tools/list/tools/call returned 200 on live local stack. See `WORKFLOW.md` §14.

## Deferred (intentional)

- Live Ollama model smoke (deterministic labeled fallback is implemented).
- Playwright/axe browser visual QA suite and screenshots.
- 3D/GSAP/Lenis public-page motion packages.
- NetworkX lineage UI/graph analysis productization.
- Helm/Locust/production observability hardening.

## Historical note

Earlier Phase 0-6 planning content in this repo is historical context. D38 superseded the old placeholder-driven plan for the current working slice; extraction-flag planning (former D23) is removed from active scope.
