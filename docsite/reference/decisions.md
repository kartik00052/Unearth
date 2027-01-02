# Decisions (D1–D37)

Summary of [`unearth-decisions.md`](https://github.com/kartik00052/Unearth/blob/main/unearth-decisions.md), the authoritative decision log. Accepted decisions are binding; proposed ones need owner confirmation before the first task that depends on them.

| ID | Title | Status | Short answer |
|---|---|---|---|
| [D1](#d1) | Layout | accepted | Module-first modular monolith; `facade.py` / `events.py`; schema-per-module; AST boundary test |
| D2 | Historical numbering | accepted | Original 14 topic titles mapped to `D<n>` IDs; no separate decision files |
| [D3](#d3) | Authentication | accepted | argon2id passwords, 15-min JWT + rotating refresh, scoped API keys |
| [D4](#d4) | Tenancy | accepted | One tenant per user in v1; `tenant_id` everywhere; Postgres RLS backstop |
| [D5](#d5) | Runtimes | accepted | Python 3.12, PostgreSQL 17, Node 22, `uv`, `npm`; Pydantic v2, SQLAlchemy 2 sync |
| D6 | Job queue | **superseded by D25** | ARQ check; replaced by Procrastinate on PostgreSQL |
| D7 | Dependencies | accepted | Approved lists per phase (`unearth-decisions.md` §4) |
| D8 | Data model | accepted | Phase 1 tables (`unearth-decisions.md` §5) |
| D9 | Demo data and ML labels | accepted | Pagila + Chinook (held-out) and synthetic generator (training) |
| D10 | Semantic types | accepted | Fixed 25-label taxonomy (`unearth-decisions.md` §7) |
| D11 | Numbers and formulas | accepted | Starting values with a fixed tuning procedure (`unearth-decisions.md` §8) |
| [D12](#d12) | LLM usage | accepted | LiteLLM, local model by default in dev; input governed by D35a |
| [D13](#d13) | Generated tools | accepted, amended by D30 | Four `SELECT`-only template families; default deny |
| D14 | Repo state | accepted | Phase 0 starts with an inspection task |
| [D15](#d15) | Frontend design | superseded (designation) | §22 direction, Schibsted Grotesk + Spline Sans Mono; `frontend/README.md` designation superseded by D34; palette/fonts replaced by D36 |
| D16 | PostgreSQL as metadata store | accepted | One instance, one Alembic history (one head), schema per module, blobs in SeaweedFS |
| D17 | Postgres lineage before graph DB | accepted | `lineage_nodes` / `lineage_edges` in Postgres + NetworkX |
| D18 | Sync DB in routes | accepted | Plain `def` routes, sync SQLAlchemy 2 sessions; no `async` DB without a decision |
| D19 | Backend first | accepted | Phase 1 backend only; thin end-to-end slices thereafter |
| D20 | DuckDB for CSV/Excel | accepted | Originals in SeaweedFS; isolated per-upload DuckDB; same `SourceConnector` interface |
| D21 | Outbox and event bus | accepted | `platform.outbox_events` written in the same transaction; idempotent subscribers |
| [D22](#d22) | Signed contract bundle | accepted | Immutable Ed25519 + `key_id` bundle in SeaweedFS; expiring status manifest |
| [D23](#d23) | Extraction switch and feature flags | **removed (D38)** | Historical; modular monolith only, no extraction flags in this slice |
| [D24](#d24) | Phase 0 owner rulings | accepted, amended by D28 | Empty baseline Alembic revision, Phase 0 deps, 0.16 before 0.15, repo-root `.env` |
| [D25](#d25) | Procrastinate on PostgreSQL; Redis removed | accepted | Supersedes D6; `JobQueue` port; Procrastinate migrations in Alembic |
| [D26](#d26) | SeaweedFS replaces MinIO server | accepted | Apache-2.0, S3 API; keep the `minio` Python client |
| [D27](#d27) | Generated API client and TypeScript pin | accepted | `@hey-api/openapi-ts@0.99.0`, app TypeScript `~6.0.2` |
| [D28](#d28) | Frontend linter: oxlint | accepted | Keep `oxlint`, not ESLint; amends D24b |
| [D29](#d29) | Lineage graph package | accepted | `@xyflow/react` replaces `reactflow` |
| [D30](#d30) | Policy engine: compiled rules | accepted | Compiled allow/mask/deny, default deny, behind `PolicyEngine`; OpenFGA deferred; amends D13 |
| [D31](#d31) | Inference and ML stack retained | accepted | LangGraph (inference workflow only), PyTorch CPU, LiteLLM, Ollama |
| [D32](#d32) | Runtime security and audit | accepted | Signed expiring `status.json`, replay protection, fail closed, local masking, bounded audit buffer |
| [D33](#d33) | Supply-chain pinning | accepted | Exact `litellm` pin (never `1.82.7`/`1.82.8`), hashed lockfiles, 14-day rule |
| [D34](#d34) | Root `frontend.md` authority | accepted | Supersedes `frontend/README.md` (D15) |
| [D35](#d35) | LLM input, audit scope, SQL validation, Markdown cleanup | accepted | Stats-only default, metadata-only audit, `sqlglot` on all tool SQL, four Markdown files deleted |
| [D36](#d36) | Visual System (Constellation on Black) | accepted | Replaces D15 palette/fonts and `AGENTS.md` §22 visual rules for the app frontend |
| [D37](#d37) | Documentation site source and Pages deploy | accepted | MkDocs Material in `docsite/` → `gh-pages`; mineral-and-slate docs palette |

---

## Key decisions in detail

### D1

Module-first layout with `facade.py` / `events.py` public surfaces, schema-per-module, no cross-module foreign keys, and an AST architecture test. Makes extraction into services mechanical.

### D3

Email + password (argon2id, minimum 12 characters, rate-limited), 15-minute HS256 JWT access token, opaque hashed refresh token rotated on use, fixed roles (`owner`, `admin`, `reviewer`, `viewer`), scoped per-tenant API keys (`ue_<8-char prefix>_<secret>`, SHA-256 stored). Every route except `/api/v1/health` requires authentication.

### D4

One tenant per user in v1; `tenant_id` comes only from the verified token/API key. Migrations run as `unearth_migrator`, app as `unearth_app`, `SET LOCAL app.tenant_id = '<uuid>'` per request transaction, RLS policies as a backstop.

### D5

Python 3.12, PostgreSQL 17 (16 everywhere if 17 is unavailable), Node 22, `uv`, `npm`. Current config uses Python >=3.12 (ackend/pyproject.toml, .python-version, Dockerfile, CI).

### D12

LiteLLM gateway; local model by default in development. The gateway accepts only `MaskedPayload` (A6); D35a governs the stats-only default and audited per-source opt-in masked samples.

### D13

Four `SELECT`-only template families: `lookup_by_key`, `filtered_list` (`limit` default 50, max 100), `aggregate` (≤1 dimension), `time_series` (fixed date-truncation units). Parameters bound only; joins only along confirmed relationships, ≤1 hop; statement timeout 5 s; row cap 1,000. Amended by D30 (compiled rules) and D35c (`sqlglot` at compile time and before execution).

### D15

Approved the `AGENTS.md` §22 direction, "signature + subtle craft" motion and self-hosted `@fontsource/schibsted-grotesk@5.3.1` + `@fontsource/spline-sans-mono@5.3.1` (both OFL-1.1, verified via `npm view`). Its `frontend/README.md` designation was superseded by D34 and its palette/fonts were replaced for the application frontend by D36.

### D22

Each approved contract version produces a signed, immutable bundle (JSON in SeaweedFS) with semantic-map version, tools, policies and eval refs, signed with Ed25519 + `key_id`, plus an expiring status manifest with replay protection. `mcp_runtime` loads the bundle and never reads the metadata database.

### D23

Feature flags and a per-module `*_client` switch (`inproc` / `http`), used only when a measured extraction trigger exists. Ask before the first task that depends on it.

### D24

Phase 0 includes one empty baseline Alembic revision (single head); Phase 0 may add OpenTelemetry packages and standard Vite React-TS packages (amended by D28); task 0.16 runs before 0.15; settings load `.env` from the repository root.

### D25

Procrastinate on PostgreSQL behind `JobQueue`; Redis removed from runtime, Compose, config and tests. Supersedes D6.

### D26

SeaweedFS (Apache-2.0, S3 API) replaces the unmaintained MinIO server; keep the `minio` Python client (Apache-2.0).

### D27

`@hey-api/openapi-ts@0.99.0` generates the TypeScript client; app TypeScript pinned to `~6.0.2` (TS7 unstable with this generator); `openapi-typekit` excluded.

### D28

Keep `oxlint` (MIT, active) as the frontend linter; do not add ESLint. Amends D24b.

### D29

Use `@xyflow/react` + `@dagrejs/dagre` for the lineage canvas; replaces the old `reactflow` v11 package name.

### D30

Compile allow/mask/deny rules into the signed contract bundle with default deny, behind a `PolicyEngine` Protocol; defer OpenFGA. Amends D13.

### D31

Retain LangGraph + `langgraph-checkpoint-postgres` for the inference workflow only, PyTorch CPU for the classifier, LiteLLM for the LLM gateway and Ollama for local dev.

### D32

`mcp_runtime` loads a signed, expiring `status.json` using Ed25519 with `key_id`, replay protection and fail-closed behaviour; applies masking inside the runtime; hosts CSV tools through Unearth; writes tool calls to a bounded durable audit buffer (metadata only).

### D34

Root `frontend.md` is the authoritative frontend specification; supersedes the `frontend/README.md` designation in D15.

### D36

Adopt "Constellation on Black" for the application frontend (Pure Void `#000000`, uppercase labels, particles and gradients restricted to the particle scene/logo and public pages only, `@fontsource/inter` fallback until `PPNeueMontreal` is licensed). Replaces D15 palette/fonts and `AGENTS.md` §22 visual rules; all usability, copy and accessibility rules continue to apply. D37 scopes the mineral-and-slate palette to this documentation site only.

### D33

Exact-pin `litellm` and never use `1.82.7` / `1.82.8` (compromised credential-stealing releases); commit hashed lockfiles; CI uses `uv sync --locked` and `npm ci`; no release younger than 14 days unless it is a security fix. See [Supply-Chain Policy](supply-chain.md).

### D35

Stats-only LLM default with audited per-source opt-in masked samples (≤5 per non-PII column); audit every request returning customer-derived data plus every tool call, approval and policy change (metadata only); `sqlglot` validates all tool SQL at compile time and before execution including `mcp_runtime`; four listed Markdown files deleted.

### D37

Dedicated MkDocs Material docs site in `docsite/` + root `mkdocs.yml` + `.github/workflows/docs.yml` deploying to `gh-pages`, as an explicit exception to `AGENTS.md` §19's Markdown-file limit. `docs/results/` remains for script-generated metrics.

