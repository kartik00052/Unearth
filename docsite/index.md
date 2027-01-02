# Unearth

**Turn an undocumented legacy database — or a folder of CSV exports — into a versioned, tested, permissioned semantic contract for AI agents, and re-validate that contract when the data changes.**

## Current implementation (D38)

This repository contains a working local-first vertical slice:

- **Backend:** FastAPI, PostgreSQL 17 metadata/read-only legacy demo, Alembic migrations, deterministic profiling + Presidio PII, Ollama ODCS v3.2 proposals with deterministic labeled fallback (no raw PII to LLM), HITL approval, compiled parameterized `SELECT`-only tools, `sqlglot` + EXPLAIN + read-only enforcement, default-deny policy, drift circuit breaker, append-only metadata-only audit.
- **MCP:** Streamable HTTP `/mcp` using `mcp==2.4.0` `MCPServer` (not FastMCP), Bearer JWT request-context auth, metadata-only `mcp.tool_call` audit.
- **Frontend:** D36 workbench (Home, Login, Sources, CSV Upload, Profile, Review/Decode, Tools/Try it, Policies, Drift, Lineage "not in this slice", Audit) with generated OpenAPI client.

## Safety boundaries

- Read-only source access only; no writes to customer databases.
- No free-form SQL execution path; compiled parameterized `SELECT`-only tools only.
- PII-aware profiling; stats/profile evidence used for proposals; deterministic fallback when Ollama is unavailable.
- Default-deny policy and metadata-only audit records.

## Start here

- [Getting Started](getting-started.md)
- [Architecture](architecture.md)
- [Decisions](reference/decisions.md)
- [Roadmap / Status](reference/roadmap.md)

## Deferred

Live Ollama smoke, Playwright/axe visual QA, 3D/GSAP/Lenis, NetworkX lineage UI, Helm/Locust. See [Roadmap / Status](reference/roadmap.md).
