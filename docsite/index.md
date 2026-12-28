# Unearth

**Turn an undocumented legacy database — or a folder of CSV exports — into a versioned, tested, permissioned semantic contract for AI agents, and re-validate that contract when the data changes.**

!!! warning "Implementation status: Phase 0 (foundations)"
    Unearth is actively in development. The [roadmap and phase status](reference/roadmap.md) track what is built. Everything in the [pipeline guides](guides/sources-ingestion.md) and the frontend design pages describes the **target design** for Phases 1–6 unless explicitly marked as implemented.

---

## What Unearth is

Legacy databases encode business meaning in cryptic identifiers like `CUST_ST_CD`. Free-form text-to-SQL agents guess joins and meanings, silently answer from wrong data, and can see more than they should. Unearth replaces guessing with an evidence-backed, human-approved contract:

1. **Connect** a read-only PostgreSQL, MySQL or SQL Server source, or upload CSV / Excel files.
2. **Profile** columns, statistics, relationships and PII.
3. **Infer** meaning in a cascade: rules, then a small CPU classifier, then an LLM for ambiguous columns only.
4. **Review** the raw data layer, the evidence and the proposed meaning side by side.
5. **Compile** approved meaning into typed, read-only tools inside a signed contract bundle.
6. **Serve** those tools through `mcp_runtime`, and send drifted tools back for re-approval.

### Explicit non-goals

Unearth deliberately does **not** build any of the following (see `AGENTS.md` §1):

- A general chatbot or generic "chat with your data" UI.
- Write access to customer databases — all source access is read-only through a dedicated read-only role.
- Free-form, unvalidated SQL execution by agents.
- Features beyond the current phase (see [Roadmap & Phase Status](reference/roadmap.md)).

---

## Inputs and outputs

| You provide (optional in parentheses) | You get |
|---|---|
| Read-only database connection, or CSV / Excel files | Data dictionary with plain-English meanings, evidence and calibrated confidence |
| (PDF manuals, glossary) | Generated MCP server and REST API with typed, read-only, tested tools |
| (Business questions) | Eval suite with pass rates |
| (Role and permission matrix) | Policy files and an automated permission tester |
| | Discovery and security-review reports, drift dashboard with alerts, lineage graph and impact analysis |

---

## Design at a glance

- **Modular monolith first**, with strict import boundaries (`facade.py` / `events.py`), one Postgres schema per module, and an AST architecture test — so extraction into services later is mechanical, not a rewrite. See [Architecture](architecture.md).
- **Cascade, not LLM by default:** rules → PyTorch CPU classifier → calibration/abstain → LiteLLM for ambiguous columns → human review. See [Semantic Inference Cascade](guides/semantic-inference.md).
- **Safety by construction:** read-only role, `sqlglot` validation of all tool SQL, `MaskedPayload` type guard for LLM input, Ed25519-signed expiring contract bundles, and a fail-closed `mcp_runtime`. See [Tools, Policy & MCP Runtime](guides/tools-policy-mcp.md).

---

## What's inside

| Section | Covers |
|---|---|
| [Getting Started](getting-started.md) | Local setup for backend and frontend on Windows PowerShell and Linux |
| [Architecture](architecture.md) | Boundaries, database ownership, async jobs, security model, Mermaid diagrams |
| [Guides](guides/sources-ingestion.md) | The full pipeline, stage by stage, labeled by implementation phase |
| [Frontend & Design](frontend/decode-view.md) | Decode view, mineral & slate tokens, typography and tech stack |
| [Reference](reference/decisions.md) | Decisions D1–D37, glossary, error taxonomy, supply-chain policy, phase status |

## Links

- [GitHub repository](https://github.com/kartik00052/Unearth) — source code and issues
- [`AGENTS.md`](https://github.com/kartik00052/Unearth/blob/main/AGENTS.md) — engineering rules and domain glossary
- [`WORKFLOW.md`](https://github.com/kartik00052/Unearth/blob/main/WORKFLOW.md) — build plan and task list
- [`unearth-decisions.md`](https://github.com/kartik00052/Unearth/blob/main/unearth-decisions.md) — decision log and data model
