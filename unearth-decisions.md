# unearth-decisions.md — Unearth

> **File: `unearth-decisions.md` (repository root).** Written 2026-12-07 as recommended defaults; D1–D22, D24, D25–D34, and D36–D38 are accepted (D6 superseded by D25 and D38; D13/D24 amended by D30/D28; D15 superseded by D36). D23 was removed as a Phase-0 blocker. **Accepted decisions become binding when accepted by the owner.**
> Agents: treat every accepted decision here as approved and do not re-ask. Ask before the first task that depends on a proposed decision. If a decision turns out wrong, stop and report it (do not work around it). The owner changes a decision by editing this file and adding a dated line to the change log (end of file).
> These close the historical conflicts in `WORKFLOW.md` Section 1. Except for the explicit pins in D27 and D33, library versions are **not** decided here: choose versions at install time under the 14-day rule (D33) and record the installed version in `WORKFLOW.md` Section 14.

---

## 1. Summary

| ID | Decision | Short answer |
|---|---|---|
| D1 | Layout | Module-first modular monolith (`WORKFLOW.md` §4.3) — **accepted** |
| D2 | Historical numbering | Original 14 topic titles mapped to `D<n>` IDs; no separate decision files |
| D3 | Authentication | Local email + password, short-lived JWT, rotating refresh token; API keys for agents/runtime |
| D4 | Tenancy | One tenant per user in v1; `tenant_id` everywhere; Postgres RLS as backstop |
| D5 | Runtimes | Python 3.12, PostgreSQL 17, Node 22, `uv`, `npm` |
| D6 | Job queue | **superseded by D25** (Procrastinate on PostgreSQL; Redis removed) |
| D7 | Dependencies | Approved lists per phase (Section 4) |
| D8 | Data model | Phase 1 tables defined in Section 5 |
| D9 | Demo data and ML labels | Pagila + Chinook (real, held-out) and a synthetic generator (training) |
| D10 | Semantic types | Fixed 25-label taxonomy (Section 7) |
| D11 | Numbers and formulas | Starting values with a fixed procedure to tune them (Section 8) |
| D12 | LLM usage | LiteLLM; local model by default in dev; LLM input governed by D35a |
| D13 | Tools and policy | Four template families, default deny (Section 9); OpenFGA deferred by D30 |
| D14 | Repo state | Phase 0 starts with an inspection task (Section 10) |
| D15 | Frontend design | §22 direction approved; signature + subtle craft motion; Schibsted Grotesk + Spline Sans Mono; `frontend/README.md` designation superseded by D34 |
| D16 | PostgreSQL as metadata store | **accepted** (Section 2) |
| D17 | Postgres lineage before graph database | **accepted** (Section 2) |
| D18 | Sync DB in routes | **accepted** (Section 2) |
| D19 | Backend first | **accepted** (Section 2) |
| D20 | DuckDB for CSV/Excel | **accepted** (Section 2) |
| D21 | Outbox and event bus | **accepted** (Section 2) |
| D22 | Signed contract bundle | **accepted** (Section 2) |
| D23 | Extraction switch and feature flags | **removed** (Phase-0 blocker; superseded by D38 — modular monolith only, no extraction flags) |
| D24 | Phase 0 owner rulings | **accepted** (Section 10), amended by D28 (oxlint) |
| D25 | Queue and Redis removal | **accepted** (Section 2): Procrastinate on PostgreSQL behind `JobQueue`; supersedes D6 |
| D26 | Object storage | **accepted** (Section 2): SeaweedFS replaces MinIO server; keep `minio` Python client / S3 API |
| D27 | API client and TypeScript | **accepted** (Section 2): `@hey-api/openapi-ts@0.99.0`, app TypeScript `~6.0.2`; `openapi-typekit` excluded |
| D28 | Frontend linter | **accepted** (Section 2): keep `oxlint`, not ESLint; amends D24b |
| D29 | Lineage graph package | **accepted** (Section 2): `@xyflow/react` replaces `reactflow` |
| D30 | Policy engine | **accepted** (Section 2): compiled allow/mask/deny rules in signed bundle, default deny, behind `PolicyEngine`; OpenFGA deferred; amends D13 |
| D31 | Inference and ML stack retained | **accepted** (Section 2): LangGraph (inference workflow only), PyTorch CPU, LiteLLM, Ollama |
| D32 | Runtime security and audit | **accepted** (Section 2): signed expiring status manifest with replay protection, fail closed; masking inside `mcp_runtime`; CSV tools hosted by Unearth; Ed25519 with `key_id`; bounded durable audit buffer |
| D33 | Supply-chain pinning | **accepted** (Section 2): exact `litellm` pin, never `1.82.7`/`1.82.8`; hashed lockfiles; `uv sync --locked` and `npm ci` in CI; no release younger than 14 days unless security fix |
| D34 | Root `frontend.md` authority | **accepted** (Section 10): root `frontend.md` supersedes `frontend/README.md` (D15); keep old file until owner asks to delete it |
| D35 | LLM input, audit scope, SQL validation, Markdown cleanup | **accepted** (Section 10): stats-only LLM default with audited opt-in masked samples; audit every customer-derived response plus tool calls/approvals/policy changes (metadata only); `sqlglot` validation of all tool SQL at compile time and before execution, including `mcp_runtime`; delete the four listed Markdown files |
| D37 | Documentation site source and Pages deploy | **accepted**: MkDocs Material site in `docsite/` + root `mkdocs.yml`, built by `.github/workflows/docs.yml` to `gh-pages`; explicit exception to `AGENTS.md` §19 Markdown-file limit |

---

## 2. Architecture and process decisions

**D1 — Layout.** Adopt the module-first layout with `facade.py` / `events.py` public surfaces, schema-per-module, no cross-module foreign keys, and the AST architecture test (`WORKFLOW.md` §4.1–4.8). Reason: nothing is built yet, so it costs nothing now and is expensive later.

**D2 — Historical decision numbers.**
Status: accepted. Date: 2026-12-07

| Original title | Decision ID |
|---|---|
| modular-monolith | D1 |
| postgresql-as-metadata-store | D16 |
| typed-tools-over-free-sql | D13 |
| postgres-lineage-before-graph-db | D17 |
| sync-db-in-routes | D18 |
| backend-first | D19 |
| duckdb-for-csv | D20 |
| authentication-and-credential-encryption | D3 |
| outbox-and-event-bus | D21 |
| tenant-isolation-and-rls | D4 |
| signed-contract-bundle | D22 |
| masked-payload-gateway-rule | D12 |
| job-queue-choice | D6 |
| extraction-switch-and-feature-flags | D23 |

D16–D20 are accepted because the documents already follow them; D21 and D22 are accepted because D30 and D32 depend on D22; D23 is removed under D38 (this repo is a modular monolith and extraction flags are out of scope).

**D5 — Runtimes.** Python **3.12** (best wheel support for PyTorch, spaCy/Presidio); PostgreSQL **17**, pinned to the same major in `docker-compose.yml`, CI and Testcontainers (if 17 is unavailable in your environment, use 16 everywhere); Node 22 (README); `uv` for Python; `npm` for the frontend (README uses it). Pydantic v2, SQLAlchemy 2.x sync (D18), `psycopg` 3.

**D6 — Job queue.** Use ARQ **only if** a quick check shows it is still maintained and works with your Python version. Put it behind a `JobQueue` interface regardless. If the check fails, evaluate a PostgreSQL-backed queue (for example Procrastinate) instead, and record the result under D6 before Phase 1 task 1.2. The `jobs` table is the source of truth either way.
Status: superseded by D25. Date: 2026-12-27

**D16 — PostgreSQL as metadata store.**
Status: accepted. Date: 2026-12-27
Context: the documents already specify Postgres as the metadata store (`WORKFLOW.md` §4.8, §5). Decision: one PostgreSQL instance and one Alembic history with exactly one head; one Postgres schema per module plus `platform`; blobs and files live in SeaweedFS (S3 API; D26), never in Postgres. Source data is read through read-only connectors, and CSV/Excel files are handled in isolated per-upload DuckDB files. Consequences: `pg_dump -n <schema>` remains the future data-move path; Alembic multi-schema behaviour must be verified on the installed version before use.

**D17 — Postgres lineage before graph database.**
Status: accepted. Date: 2026-12-27
Context: lineage is already specified in Postgres (`AGENTS.md` §8, `WORKFLOW.md` §5 Phase 5). Decision: store lineage in `lineage_nodes` and `lineage_edges` (Postgres) and use NetworkX for analysis. Node types: `source_table`, `source_column`, `concept`, `tool`, `policy`, `eval`, `consumer`. Edge types: `joins_to`, `derived_from`, `used_by`, `protected_by`, `tested_by`. Use these exact names.

**D18 — Sync DB in routes.**
Status: accepted. Date: 2026-12-27
Context: the documents already use synchronous routes (`AGENTS.md` §7.1, `WORKFLOW.md` §4.9 A9, D5). Decision: FastAPI endpoints are plain `def` using synchronous SQLAlchemy 2.x sessions (`psycopg` 3); long or heavy work goes to Procrastinate workers on PostgreSQL (D25). Do not introduce `async` DB code without a new decision entry. Set DB `pool_size + max_overflow` to at least the allowed concurrent route threads and test under load.

**D19 — Backend first.**
Status: accepted. Date: 2026-12-27
Context: the phase order is already fixed (`AGENTS.md` §4, `WORKFLOW.md` §5, §8.3). Decision: Phase 1 is backend only (Data in); Phase 2 adds the first frontend screens after the endpoint is in OpenAPI with typed errors and an example, lists are paginated, and demo data exists. Features are built as thin end-to-end slices.

**D20 — DuckDB for CSV/Excel.**
Status: accepted. Date: 2026-12-27
Context: the CSV/Excel path is already specified (`AGENTS.md` §7.5, §8, `WORKFLOW.md` §4.2, §5). Decision: uploaded originals go to SeaweedFS (S3 API; D26); parsed data is loaded into an isolated per-upload DuckDB file and profiled with the same `SourceConnector` interface as SQL sources so profiling code is source-agnostic. Never load a whole file into memory; stream and sample.

**D21 — Outbox and event bus.**
Status: accepted. Date: 2026-12-27
Context: `WORKFLOW.md` §4.7 and §5 already describe module reactions. Decision: a module writes an event row to `platform.outbox_events` in the same transaction as its own change; a dispatcher (worker) delivers events to idempotent subscribers. Events are Pydantic models with `event_id`, `tenant_id`, `occurred_at`, `schema_version`.

**D22 — Signed contract bundle.**
Status: accepted. Date: 2026-12-27
Context: `WORKFLOW.md` §4.9 A5 and §5 task 4.5 already specify the bundle. Decision: each approved contract version produces a signed, immutable contract bundle (JSON in SeaweedFS via S3 API; D26) containing the semantic-map version, tools, policies, and eval refs, signed with Ed25519 + `key_id` and an expiring status manifest with replay protection, fail closed (D32); `mcp_runtime` loads the bundle and never reads the metadata database. D30 and D32 depend on this decision.

**D25 — Procrastinate on PostgreSQL; Redis removed.**
Status: accepted. Date: 2026-12-27. Supersedes D6.
Context: D6 required a maintenance check before Phase 1 task 1.2. ARQ is in maintenance-only mode; Redis is tri-licensed (RSALv2/SSPLv1/AGPLv3) and adds a separate service.
Decision: use Procrastinate on PostgreSQL behind the existing `JobQueue` port, with `jobs` as source of truth and Procrastinate migrations included in our Alembic history (`procrastinate.contrib.alembic:versions` in `version_locations`). Remove Redis from runtime, Compose, config, and tests. Package versions are chosen at install time under D33.
Alternatives considered: ARQ + Redis (maintenance/licence concerns), Temporal (too heavy for the current phase).
Consequences: one fewer infrastructure service; worker deployment stays per queue; Procrastinate Alembic integration and `abort_requested` retry behaviour must be verified on the installed version.

**D26 — SeaweedFS replaces the MinIO server.**
Status: accepted. Date: 2026-12-27.
Context: the MinIO server repository is unmaintained/archived; SeaweedFS (Apache-2.0) is active and exposes the S3 API.
Decision: run SeaweedFS as the object store; keep the `minio` Python client (Apache-2.0) and the S3 interface. Operations to verify: `PutObject`, `GetObject`, `HeadObject`, `DeleteObject`, `ListObjectsV2`, `PutBucketVersioning`, presigned URLs, multipart upload, completion, abort, and cleanup. Package versions are chosen at install time under D33.
Alternatives considered: MinIO server (unmaintained), local filesystem (no S3 semantics for the customer runtime).
Consequences: bucket/credential environment names and Compose service change in a later code task; no change to repository layout.

**D27 — Generated API client and TypeScript pin.**
Status: accepted. Date: 2026-12-27. Replaces `openapi-typescript` + `openapi-fetch` in D7/D24.
Context: `openapi-typescript` and `openapi-fetch` are in maintenance mode (no security patches); stable `@hey-api/openapi-ts@0.99.0` (MIT, CVE-2026-48819 fixed in 0.97.3) lacks TypeScript 7 support and crashes under TS7 (`hey-api#4235`, `#4507`). `openapi-typekit` was considered and excluded by the owner.
Decision: generate the frontend API client with `@hey-api/openapi-ts@0.99.0` and pin app TypeScript to `~6.0.2`. Follow-up note: return to TypeScript 7 once `@hey-api/openapi-ts` promotes its custom `ts-compiler` (no TypeScript dependency) to a stable release.
Alternatives considered: two-package TS7 side-by-side compilers (rejected), prerelease `@hey-api/openapi-ts@0.0.0-next-*` (rejected due to prerelease risk), `openapi-typekit` (excluded).
Consequences: `frontend/package.json`, the `generate:client` script and `make client` change in a later code task; generated files stay generated-only.

**D28 — Frontend linter: oxlint.**
Status: accepted. Date: 2026-12-27. Amends D24b.
Context: `oxlint` (MIT, active) is already installed and used by `npm run lint`; ESLint (MIT) is viable but adds a second linter.
Decision: keep `oxlint`; do not add ESLint.
Alternatives considered: ESLint (rejected by owner).
Consequences: update Phase 0/2 acceptance and CI wording to `oxlint`.

**D29 — Lineage graph package: @xyflow/react.**
Status: accepted. Date: 2026-12-27.
Context: `@xyflow/react` (MIT, SLSA provenance) is the current React Flow package; `reactflow` is the old v11 name.
Decision: use `@xyflow/react` and `@dagrejs/dagre` for the lineage canvas; replace `reactflow`. Package versions are chosen at install time under D33.
Alternatives considered: `reactflow` v11 (old package name).
Consequences: Phase 5 frontend task and UI spec cite `@xyflow/react` and `@dagrejs/dagre`.

**D30 — Policy engine: compiled rules, OpenFGA deferred.**
Status: accepted. Date: 2026-12-27. Amends D13.
Context: OpenFGA server is Apache-2.0 and security-fixed, but adds an infrastructure service and a strict DSL before the policy model is proven.
Decision: compile allow/mask/deny rules into the signed contract bundle (D22) with default deny, behind a `PolicyEngine` Protocol; defer OpenFGA. Keep the four tool template families and all permission probes.
Alternatives considered: OpenFGA from Phase 4 (deferred by owner).
Consequences: Phase 4 task 4.6 implements the compiled-rule engine instead of `infra/openfga/model.fga`; `openfga-sdk` leaves the approved list.

**D31 — Inference and ML stack retained.**
Status: accepted. Date: 2026-12-27.
Context: owner confirmed the inference and ML choices after the maintenance review.
Decision: keep LangGraph + `langgraph-checkpoint-postgres` for the inference workflow only, PyTorch CPU for the classifier, LiteLLM for the LLM gateway, and Ollama (MIT) for local dev. Package versions are chosen at install time under D33.
Alternatives considered: replacing LangGraph or the local model (not chosen).
Consequences: no change to Phase 3 architecture; D33 governs the `litellm` pin.

**D32 — Runtime security, masking, and audit model.**
Status: accepted. Date: 2026-12-27.
Context: `mcp_runtime` runs near customer data and consumes the signed contract bundle (D22).
Decision: `mcp_runtime` loads a signed, expiring status manifest using Ed25519 with a `key_id`, replay protection, and fail-closed behaviour; applies masking inside `mcp_runtime`; hosts CSV tools through Unearth; writes tool calls to a bounded durable audit buffer (no raw customer values).
Consequences: runtime and bundle tasks must implement signatures, expiry, replay tracking, and bounded audit durability before any tool is exposed.

**D33 — Supply-chain pinning policy.**
Status: accepted. Date: 2026-12-27.
Context: `litellm 1.82.7`/`1.82.8` were compromised (credential-stealing release to `models.litellm.cloud`); pick a later safe release at install time under the 14-day rule.
Decision: exact-pin `litellm` and never use `1.82.7` or `1.82.8`; commit lockfiles with hashes; CI uses `uv sync --locked` and `npm ci`; do not adopt a release younger than 14 days unless it is a security fix.
Alternatives considered: caret/compatible ranges and unpinned installs (rejected).
Consequences: `backend/pyproject.toml`, `frontend/package.json`, lockfiles, and CI workflows change in a later code task; `README.md` documents the commands.

**Git and CI.** Feature branches named `feat/<phase>-<topic>`, Conventional Commits, no direct pushes to `main`. CI runs lint, types, tests, `alembic heads`, OpenAPI-is-current check, and frontend lint + build.

**Out of scope (say no unless the owner changes this file):** write access to customer databases, free-form SQL by agents, multi-tenant-per-user membership, SSO/OIDC (the seam exists, see D3), cloud deployment (Phase 6 targets local Kubernetes only).

---

## 3. Authentication, tenancy, secrets

**D3 — Authentication.**
- **Users:** email + password. Hash with **argon2id**. Password minimum 12 characters, no composition rules, rate-limited login (per IP and per account).
- **Session:** JWT access token (15 minutes, HS256, secret from the environment) + opaque refresh token (14 days) stored **hashed** in the database, rotated on every use, revoked on logout and on reuse detection.
- **Roles (fixed set):** `owner`, `admin`, `reviewer`, `viewer`. Reviewers approve semantic maps; admins manage sources/policies; owners manage users.
- **Agents and the MCP runtime:** per-tenant **API keys** with scopes (not user JWTs). Format `ue_<8-char prefix>_<secret>`; store only a SHA-256 of the secret plus the prefix; show the key once at creation; keys are revocable and have `last_used_at`.
- **Seam for later:** an `AuthProvider` interface in `identity/` so OIDC can be added without touching routes.
- **Every route** except `GET /api/v1/health` requires authentication; a parametrised test enforces this.

**D4 — Tenancy.**
- A user belongs to exactly one tenant in v1. The tenant id comes only from the verified token/API key, never from request bodies.
- Every table has `tenant_id`; every repository method takes it.
- **Row-level security as a backstop:** run migrations as a separate owner role (`unearth_migrator`) and the app as a non-owner role (`unearth_app`) — table owners bypass RLS. Each request transaction runs `SET LOCAL app.tenant_id = '<uuid>'`; policies compare `tenant_id` to it. Two-tenant isolation tests run against the app role.

**Secrets.** Source credentials are encrypted at rest with AES-GCM via `core/secrets.py` (key id stored with ciphertext). Dev key from the environment (`UNEARTH_MASTER_KEY`); production would use a KMS (out of scope now). The API never returns credentials, only "set/not set".

---

## 4. Dependencies approved per phase

Any package not listed still needs approval (purpose, alternative, licence, maintenance).

| Phase | Approved |
|---|---|
| 0 | `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `psycopg[binary]`, `alembic`, `procrastinate[alembic]` (D25), `pytest`, `httpx`, `testcontainers`, `ruff`, `mypy`, `pre-commit`, `PyJWT`, `argon2-cffi`, `opentelemetry-api`, `opentelemetry-sdk`, plus the standard Vite React-TS packages, `typescript ~6.0.2` (D27), and `oxlint` (D28) |
| 1 | `duckdb`, `minio` (Python client only, D26), `python-multipart`, `cryptography`, `charset-normalizer` (chosen over `chardet`, which is LGPL), `presidio-analyzer` + the small English spaCy model, `sqlalchemy` drivers for MySQL/MSSQL **only when those connectors are built** |
| 2 | Frontend: `react`, `react-router`, `@tanstack/react-query`, `react-hook-form`, `zod`, `tailwindcss`, shadcn/ui, `lucide-react`, `vitest`, `@playwright/test`, `@axe-core/playwright`, `@hey-api/openapi-ts@0.99.0` (D27) |
| 3 | `torch` (CPU), `scikit-learn`, `litellm` (exact pin, never `1.82.7`/`1.82.8`, D33), `langgraph` + `langgraph-checkpoint-postgres` (D31), `pyyaml`, `faker` |
| 4 | `sqlglot`, official MCP Python SDK (OpenFGA deferred by D30) |
| 5 | `numpy`, `scipy`, `networkx`, `sentence-transformers` (embedding drift), `@xyflow/react` (frontend, D29), `@dagrejs/dagre` (lineage layout, D29) |
| 6 | `opentelemetry-*`, `langfuse` client, k6 (external tool) |

Except for the explicit pins in D27 and D33, versions are chosen at install time under the 14-day rule (D33) and recorded in `WORKFLOW.md` §14. Lockfiles are committed with hashes; CI uses `uv sync --locked` and `npm ci` (D33).

---

## 5. Data model — Phase 1 (D8)

One Postgres schema per module (`identity`, `audit`, `sources`, `profiling`, `platform`). All tables: `id uuid pk default gen_random_uuid()`, `tenant_id uuid not null`, `created_at timestamptz default now()`, `updated_at timestamptz`. Statuses are `text` with `CHECK` constraints. No cross-module foreign keys (ids are validated through facades). Record the final DDL in this file, Section 5.

```text
identity.tenants        name (unique), status
identity.users          email (unique on lower(email)), password_hash, role, is_active, last_login_at
identity.refresh_tokens user_id, token_hash (unique), expires_at, revoked_at, replaced_by
identity.api_keys       name, key_prefix (unique), key_hash, scopes text[], last_used_at, revoked_at   [created in Phase 4]

audit.audit_events      actor_type, actor_id, action, resource_type, resource_id, outcome,
                        metadata jsonb (never raw customer values), correlation_id, occurred_at     [append-only]

sources.sources         name (unique per tenant), kind, status, credentials_ciphertext bytea, key_id,
                        options jsonb, last_tested_at, last_test_ok, created_by
sources.uploads         source_id, filename, content_type, size_bytes, sha256, storage_key, status,
                        detected jsonb (encoding, delimiter, header row), created_by
                        unique (tenant_id, source_id, sha256)            -- content-hash de-duplication

platform.jobs           type, status (queued|running|succeeded|failed|cancelled), progress smallint 0-100,
                        idempotency_key, payload jsonb (ids and settings only), error_code, error_summary,
                        correlation_id, created_by, started_at, finished_at
                        unique (tenant_id, type, idempotency_key)
platform.outbox_events  seq bigint identity, event_id uuid unique, aggregate_type, aggregate_id, event_type,
                        payload jsonb, status, attempt_count, published_at                           [Phase 1 task 1.20]

profiling.profiles              source_id, job_id, status, method (full|sample), sample_size, profile_version, summary jsonb, started_at, finished_at
profiling.profile_tables        profile_id, schema_name, table_name, row_count, row_count_is_estimate
profiling.profile_columns       profile_table_id, column_name, ordinal, declared_type, inferred_type, null_count, null_rate,
                                distinct_count, distinct_is_estimate, min_value text, max_value text,
                                top_values jsonb (masked or omitted when is_pii), distribution jsonb,
                                is_pii bool, pii_types text[], key_candidate bool
profiling.relationship_candidates profile_id, child_column_id, parent_column_id, overlap_ratio, parent_uniqueness,
                                evidence jsonb, status (suggested|confirmed|rejected)
```

**Phase 3 tables (create then, same rules):**
`semantics.concepts` (name, definition) · `semantics.semantic_map_versions` (source_id, version int, status `draft|approved|superseded`, approved_by, approved_at, classifier_artifact_version; approved rows immutable) · `semantics.proposals` (map_version_id, target_type `column|table`, target_id, meaning, concept_id, confidence real, confidence_label, is_unknown, evidence jsonb, model/prompt/artifact versions, input_fingerprint, degraded bool, status `pending|approved|edited|rejected`) · `semantics.reviews` (proposal_id, reviewer_id, action, edited_meaning, note).
**Phase 4–5 tables:** decide at phase start by following the same rules; `tools.tool_versions` is immutable once approved; `lineage.lineage_nodes/edges` use the exact node/edge type names in `WORKFLOW.md` §5 (Phase 5).

---

## 6. Demo data and ML labels (D9)

**Principle:** train on data we generate and fully understand; test only on real schemas the model has never seen.

| Use | Data | Licence handling |
|---|---|---|
| **Held-out test + demo** | **Pagila** (PostgreSQL sample, PostgreSQL licence) and **Chinook** (sample music store database). Two real schemas with real foreign keys. | Verify each licence from its own repository before committing, and record it in this file (Section 6). If a licence cannot be confirmed, replace it with a schema you write yourself. |
| **Training + validation** | **Synthetic generator** (`backend/ml/data/synth.py`) using `faker`: for each semantic type (Section 7) several value generators and several name styles (clean, abbreviated, legacy like `cust_nm`, `FLD07`, language variants). Whole synthetic **schemas** are generated from seeds. | Own code + `faker`; document seeds and version. |
| **Split** | By schema: seeds A→train, B→validation; Pagila/Chinook→test only, never used for tuning. | Test: no schema appears in two splits. |

**Labels:** synthetic labels are exact by construction. For Pagila/Chinook you hand-label every column in `demo/ground_truth.yaml` (expect roughly 150–250 columns; budget one evening) as `{table, column, semantic_type, business_meaning, notes}`. A second pass a day later catches inconsistencies; record disagreements. **This labeling is the one job only you can do** — the agent drafts the file, you correct it.

**`demo/uglify_schema.py`:** deterministic (seeded) renaming of Pagila/Chinook columns into legacy styles (abbreviation, vowel dropping, numeric suffixes, prefix noise), writing a mapping file so ground truth maps back.
**Drift demo (`demo/inject_drift.py`):** scripted, seeded changes: rename a column, change a type, add a column, shift a numeric distribution by a stated amount, introduce a new category share, raise null rate. The script writes a manifest of what it changed — the ground truth for drift precision/recall.
**`demo/sample_questions.yaml`:** 20 business questions per demo database (for example "How many rentals per customer last month?") each mapped to the tool that should answer it, used by eval generation.

---

## 7. Semantic-type taxonomy (D10) — fixed 25 labels

`person_name`, `email`, `phone`, `street_address`, `city`, `region_state`, `country`, `postal_code`, `url`, `ip_address`, `identifier_primary`, `identifier_foreign`, `currency_amount`, `quantity`, `percentage`, `rating`, `latitude`, `longitude`, `date`, `timestamp`, `duration`, `boolean_flag`, `status_or_category`, `free_text`, `other_unknown`.

Adding or renaming a label requires a new `D<n>` decision entry (it invalidates trained artifacts and ground truth). `other_unknown` is a legitimate answer, and the system must prefer it over a guess.

---

## 8. Numbers and formulas (D11)

These are **starting values**. Each is tuned only through the stated procedure, with results printed by a script and saved in `docs/results/` (not Markdown, never hand-typed). Never tune a threshold on the test set.

**Profiling**
- Full scan up to 1,000,000 rows; above that, a deterministic sample of 100,000 rows (seeded). Sampled statistics are labelled **estimate** with the sample size.
- Top values: 20 per column; PII columns store masked values or none.
- Key candidate: distinct ratio ≥ 0.999 and null rate 0.
- **Relationship candidate:** child distinct count ≥ 10; ≥ 95% of the child's distinct non-null values exist in the parent; parent distinct ratio ≥ 0.99; compatible types. Name similarity is a tie-break only. Report precision on Pagila/Chinook from a script; set the *accepted* false-positive ceiling in the test **before** looking at results.

**Classifier (PyTorch)**
- Input features: character n-gram hashes of the column name (+ token features) and value-statistics features (length, digit/alpha ratios, distinct ratio, pattern shape counts). Small MLP (2 hidden layers, ≤ 256 units). Fixed seeds. CPU only.
- **Calibration:** temperature scaling on the validation split; report ECE and a reliability table.
- **Abstain rule:** pick the lowest threshold where precision on *accepted* validation predictions ≥ **0.95**; below it the label is `other_unknown`.

**Confidence (shown to users):**
- A small logistic regression (scikit-learn) fitted on the validation split combines: calibrated classifier probability, probability margin, rule-agreement (0/1), LLM-verifier agreement (0/1), evidence count, name↔value consistency. It outputs a probability, which is then calibrated again and checked with ECE.
- Labels: **High** ≥ 0.85, **Medium** 0.60–0.85, **Low** < 0.60 (starting cut-offs; adjust only to hit High-precision ≥ 0.95 on validation).
- The LLM never reports its own confidence as a number that is shown.

**Drift (starting thresholds; tune on `inject_drift.py` manifests and no-drift resamples)**

| Signal | Rule |
|---|---|
| Numeric distribution | PSI with 10 quantile bins from the baseline: < 0.10 none, 0.10–0.25 moderate, > 0.25 significant. KS: flag only if **D ≥ 0.10 and p < 0.01** (p-values alone flag trivial shifts on large data). |
| Categorical | PSI on category shares; flag a new category with ≥ 5% share. |
| Null rate | Change of ≥ 5 percentage points. |
| Schema | Column removed, renamed, or type changed ⇒ **breaking**; column added ⇒ informational. |
| Embedding (text columns) | Local sentence-embedding model (small, permissive licence); cosine distance between baseline and current centroids; initial flag ≥ 0.10. Tune on injected text drift. |
- **Acceptance:** recall ≥ 0.90 on injected *significant* drift, and false-alarm rate ≤ 5% on 20 resamples of unchanged data. Report both from a script.

**Evals gate (`evals-gate.yml`)**: tool correctness ≥ 95% on generated cases; **permission-safety 100% (zero leaks)**; classifier macro-F1 may not drop more than 2 points versus `main`.

**Performance targets for Phase 6 (to be measured, not claimed):** profile a 1M-row CSV in under 60 s on a stated laptop-class machine; API p95 under 300 ms for list/detail endpoints at a stated load. Publish results with the environment.

---

## 9. LLM, tools and policy (D12, D13)

**D12 — LLM.**
- All calls go through the gateway (LiteLLM). **Model names are configuration only.** Development default: a small local model served through Ollama (no paid API required); a hosted model can be selected by environment variable. The agent must not hard-code a model name.
- **LLM input (D35a, specified in `AGENTS.md` §7.4):** stats-only by default (no sample values); masked samples are off by default, enabled per source, at most five masked values per non-PII column, and audited. The gateway accepts only `MaskedPayload` (D12).
- Timeouts 30 s, 2 retries with jittered backoff, circuit breaker, cache keyed by input fingerprint, temperature 0 for deterministic tasks.
- Tests never call a live model; recorded realistic responses are used at the gateway boundary.

**D13 — Generated tools.** Phase 4 supports exactly four template families:
1. `lookup_by_key` — single row by a key column.
2. `filtered_list` — equality filters on allow-listed columns, pagination, `limit` default 50, max 100.
3. `aggregate` — `count/sum/avg/min/max` grouped by at most one allow-listed dimension.
4. `time_series` — one measure bucketed with a fixed set of date-truncation units.

Rules: parameters bound only; joins only along **confirmed** relationships and at most one hop; statement timeout 5 s; row cap 1,000; `SELECT` only; tool SQL validation follows `AGENTS.md` §7.3 (D35c) and rejects everything else with `UNSAFE_SQL_REJECTED`. Every tool version is immutable once approved.
**Policy (compiled rules, D30):** default deny; role × object permissions compiled into the signed contract bundle (D22) behind `PolicyEngine`; column decisions are `allow | mask | deny`; masking functions: `redact`, `last4`, `hash_prefix`, `null`; masking is applied inside `mcp_runtime` (D32). The permission tester runs these probes every time: cross-tenant request, forbidden column via parameter, prompt-injection text in a filter value, forged tenant id.

---

## 10. Repo state and first steps (D14)

The agent has not seen your repo. **Task 0.0 is an inspection:** list what exists (`Makefile`, `docker-compose.yml`, `.env.example`, `scripts/`, `frontend/`, decision entries in this file), compare with `WORKFLOW.md` Phase 0, and report gaps. Do not recreate files that exist; extend them.
Order after that: tasks 0.1 → 0.17 in `WORKFLOW.md` §5 (0.16 before 0.15, D24); Phase 0 stays small (no feature code).

**D15 — Frontend design direction and documentation exception.**
Status: accepted. Date: 2026-12-24
Context: the human wants a distinctive, premium, action-driven animated frontend that does not read as generic generated UI, and asked for the design specification to live in `frontend/README.md`. `AGENTS.md` §22 already fixes the design direction; §19 normally allows only four root Markdown documents; §22.7 restricts motion.
Decision: use `AGENTS.md` §22 as written, with the Decode view as the hero; motion level "signature + subtle craft" (one approval-resolution signature moment plus restrained functional craft, no scroll reveals or animated gradients); self-hosted `@fontsource/schibsted-grotesk@5.3.1` and `@fontsource/spline-sans-mono@5.3.1` (both OFL-1.1, verified via `npm view`); `frontend/README.md` holds the approved design/engineering spec as an explicit human exception to §19.
Alternatives considered: root `README.md` only (rejected by human); signature-only motion (subtle craft preferred); other font pairings (deferred to token change).
Consequences: `frontend/README.md` is maintained alongside the four root documents; Phase 2 and Phase 3 task 3.14 implement the spec; visual QA follows `AGENTS.md` §23.2 before any screen is reported done.

---

## 11. Inputs only you can provide

1. Commit this file (it approves everything above) or edit the lines you disagree with.
2. Confirm Pagila and Chinook licences are acceptable to you (the agent will quote them) — or name your own schema.
3. Hand-label `demo/ground_truth.yaml` (agent drafts; you correct).
4. Decide your LLM access (local Ollama or a hosted key) before Phase 3.
5. ~~Decide whether the frontend uses the design direction in `AGENTS.md` Section 22 as written~~ — approved 2026-12-24 (D15).

**D24 — Phase 0 owner rulings.**
Status: accepted. Date: 2026-12-27
a. Phase 0 includes one empty baseline Alembic revision, so `alembic heads` shows exactly one head (D24a).
b. Phase 0 may add `opentelemetry-api`, `opentelemetry-sdk`, and the standard Vite React-TS packages (amended by D28: keep `oxlint`, not ESLint).
c. Task 0.16 (frontend skeleton) runs before task 0.15 (CI + pre-commit) (D24c).
d. Settings load `.env` from the repository root regardless of the working directory (D24d).

**D34 — Root `frontend.md` is the authoritative frontend specification.**
Status: accepted. Date: 2026-12-27. Supersedes the `frontend/README.md` designation in D15.
Context: the human created root `frontend.md` on 2026-12-24 as the single frontend design and implementation reference; D15 had designated `frontend/README.md` as the approved §19 exception.
Decision: root `frontend.md` supersedes `frontend/README.md` (D15). Keep `frontend/README.md` until the owner explicitly asks to delete it. The document-count rules in `AGENTS.md` §0/§19, `WORKFLOW.md` §0/§1/§11/§14, and `README.md` therefore name two approved Markdown exceptions: `frontend/README.md` (D15, kept until deletion requested) and root `frontend.md` (D34, authoritative frontend spec).
Alternatives considered: deleting `frontend/README.md` immediately (not chosen).
Consequences: `frontend.md` remains tracked; its deletion is a separate owner-directed task.

**D35 — LLM input, audit scope, SQL validation, and Markdown cleanup (owner rulings).**
Status: accepted. Date: 2026-12-27. Operational specifications live once in `AGENTS.md` §7.4, §7.6, and §7.3.
a. **LLM input (§7.4):** samples are off by default (stats-only), enabled per source, at most five masked values per non-PII column, and audited (metadata only). Amends the D12 masking wording.
b. **Audit (§7.6):** record every request that returns customer-derived data, every tool call, every approval, and every policy change; store metadata only, never values.
c. **SQL (§7.3):** validate all tool SQL, fixed templates included, with `sqlglot` at compile time and again before execution; profiling queries use a read-only role, dialect-quoted identifiers, and bound values. `mcp_runtime` validates with the same rules before execution using allow-lists from the signed bundle, with no `app.modules` import and no metadata DB access.
d. **Markdown cleanup:** delete the four listed Markdown files: `frontend/README.md`, `contracts/README.md`, `backend/ml/README.md`, and `backend/ml/datasets/sources.md` (the generated-contract note moves into `README.md`; the two `backend/ml` files are empty).

> **D35 note:** `frontend/README.md` was deleted under D35 at the owner's request; root `frontend.md` (D34) is the sole frontend specification. Historical D15/D34 text and change-log rows are retained as written.

## D36 — Visual System (Constellation on Black)
- **Date:** 2026-12-27
- **Status:** Accepted
- **Replaces:** D15 palette/fonts and `AGENTS.md` §22 visual rules.
- **Decision:** Adopt the constellation-on-black visual system defined in `frontend.md`.
  - Pure Void (`#000000`) canvas across all pages.
  - Uppercase nav, button, and eyebrow labels (`14px`, weight `600`, `0.025em` tracking, `"ss01"`).
  - 3D/ambient particles and gradients are allowed **inside the particle scene and logo only**, and **on public pages (`/`, `/login`) only**, or behind a lazy-loaded, off-by-default toggle on `/app/*` workbench routes so they never block table readability or Phase 2 delivery.
  - Workbench routes (`/app/*`) use the exact same tokens with **no particles by default and no smooth scroll**; `#15846e` (Deep Verdant) is the valid hex value.
  - `PPNeueMontreal` requires a web license before shipping; do not commit commercial font files to a public repo. Use `@fontsource/inter` as the public-safe fallback and `@fontsource/spline-sans-mono` strictly for raw identifiers/SQL/sample values.
  - All `AGENTS.md` §22 usability, copy, and accessibility rules continue to apply unchanged.

## D37 — Documentation site source and GitHub Pages deploy
- **Date:** 2026-12-28
- **Status:** Accepted
- **Context:** a public documentation site is required at `https://kartik00052.github.io/Unearth/`, matching the MkDocs Material layout, navigation, and Pages deployment of the PhronesisML site. `AGENTS.md` §19 normally permits only the four root Markdown documents plus root `frontend.md` (D34), and `docs/results/` is reserved for script-generated metrics; a static site source adds Markdown pages.
- **Decision:** allow a dedicated documentation site source folder `docsite/` (Markdown plus `stylesheets/extra.css`), root `mkdocs.yml` (`docs_dir: docsite`), and `.github/workflows/docs.yml` deploying to `gh-pages`. `docs/results/` remains script-generated metrics only and gains no site content; the four root documents remain the source of truth. The site uses the matte mineral-and-slate palette (`#ECEFEA`, `#1B2A28`, `#0B7A63`) with dark mode by default and an optional light toggle, and cites Schibsted Grotesk + Spline Sans Mono as the application's documented font direction. This palette choice is scoped to the documentation site and does not amend D36 for the application frontend. `mkdocs` and `mkdocs-material` are exact-pinned in the workflow under D33.
- **Alternatives considered:** using `docs/` as the MkDocs source (rejected: conflicts with `docs/results/` reservation); Docusaurus or VitePress (rejected: heavier toolchain and weaker match to PhronesisML); putting site content in root docs (rejected: not a navigable docs site).
- **Consequences:** website content lives in `docsite/` and is not treated as project status or decision records. Content must stay synced with `AGENTS.md`, `WORKFLOW.md`, `unearth-decisions.md`, `frontend.md`, and `README.md`; planned Phase 1–6 features must be labeled as planned with no invented metrics.

## D38 — Local-first vertical slice reset (supersedes D6/D22/D25 deployment machinery)
- **Date:** 2027-01-01
- **Status:** Accepted
- **Context:** Six phases of documentation produced 340 zero-byte placeholder files and an unbuildable Phase-0 stall. A working, tested end-to-end slice must ship first.
- **Decision:**
  - Python `>=3.12` pinned consistently in `backend/pyproject.toml`, `backend/.python-version`, ruff `py312`, mypy `3.12`, Dockerfile, and CI. Frontend TypeScript `~6.0.2` (D27) with `@hey-api/openapi-ts@0.99.0`.
  - No Redis, no MinIO server, no SeaweedFS signed bundles or `status.json` polling, no Procrastinate/outbox bus, no PyTorch 25-label classifier, no PDF/glossary ingestion, no NetworkX lineage UI, no Helm charts. Sync FastAPI + PostgreSQL until load justifies a queue.
  - Secrets (`DATABASE_URL`, `READ_ONLY_DATABASE_URL`, `UNEARTH_MASTER_KEY`, `JWT_SECRET`) are Pydantic `SecretStr` with fail-fast validation.
  - Local Ollama (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`) is used for candidate ODCS v3.2 semantic proposals only, with a stats-only payload (no raw values/PII); an LLM is never inside the SQL enforcement path. Deterministic rule-based proposals are the explicit, labelled fallback when Ollama is unavailable.
  - Tool SQL is compiled from approved fields into typed parameterized `SELECT` templates; every rendered statement passes `sqlglot` AST allowlist validation, `EXPLAIN`, `statement_timeout`, row cap, and read-only DB role checks. Policy is default-deny compiled allow/mask/deny per role.
  - MCP server exposes approved, role-filtered read-only tools over Streamable HTTP (`tools/list`, `tools/call`).
  - D23 (extraction flags) is removed as a Phase-0 blocker; this repo remains a modular monolith.
  - D37 remains scoped to `docsite/` only; D36 remains authoritative for the application frontend.
- **Alternatives considered:** keep full Phase 0–6 scaffolding (rejected: no executable code, contradictory configs); adopt microservice extraction flags (rejected: premature).
- **Consequences:** all 0-byte placeholders are deleted; CI runs a real adversarial SQL corpus and an end-to-end smoke path.

## D38 — Local-first vertical slice reset (supersedes D6/D22/D25 deployment machinery)
- **Date:** 2027-01-01
- **Status:** Accepted
- **Context:** Six phases of documentation produced 340 zero-byte placeholder files and an unbuildable Phase-0 stall. A working, tested end-to-end slice must ship first.
- **Decision:**
  - Python `>=3.12` pinned consistently in `backend/pyproject.toml`, `backend/.python-version`, ruff `py312`, mypy `3.12`, Dockerfile, and CI. Frontend TypeScript `~6.0.2` (D27) with `@hey-api/openapi-ts@0.99.0`.
  - No Redis, no MinIO server, no SeaweedFS signed bundles or `status.json` polling, no Procrastinate/outbox bus, no PyTorch 25-label classifier, no PDF/glossary ingestion, no NetworkX lineage UI, no Helm charts. Sync FastAPI + PostgreSQL until load justifies a queue.
  - Secrets (`DATABASE_URL`, `READ_ONLY_DATABASE_URL`, `UNEARTH_MASTER_KEY`, `JWT_SECRET`) are Pydantic `SecretStr` with fail-fast validation.
  - Local Ollama (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`) is used for candidate ODCS v3.2 semantic proposals only, with a stats-only payload (no raw values/PII); an LLM is never inside the SQL enforcement path. Deterministic rule-based proposals are the explicit, labelled fallback when Ollama is unavailable.
  - Tool SQL is compiled from approved fields into typed parameterized `SELECT` templates; every rendered statement passes `sqlglot` AST allowlist validation, `EXPLAIN`, `statement_timeout`, row cap, and read-only DB role checks. Policy is default-deny compiled allow/mask/deny per role.
  - MCP server exposes approved, role-filtered read-only tools over Streamable HTTP (`tools/list`, `tools/call`).
  - D23 (extraction flags) is removed as a Phase-0 blocker; this repo remains a modular monolith.
  - D37 remains scoped to `docsite/` only; D36 remains authoritative for the application frontend.
- **Alternatives considered:** keep full Phase 0–6 scaffolding (rejected: no executable code, contradictory configs); adopt microservice extraction flags (rejected: premature).
- **Consequences:** all 0-byte placeholders are deleted; CI runs a real adversarial SQL corpus and an end-to-end smoke path.

## Change log

| Date | Change | By |
|---|---|---|
| 2026-12-07 | Initial recommended decisions | proposed |
| 2026-12-24 | Consolidated documentation into four root files; status in `WORKFLOW.md` §14, metrics in `docs/results/` | opencode |
| 2026-12-24 | D15 — frontend design spec in `frontend/README.md`, signature + subtle craft motion, verified font packages | human + opencode |
| 2026-12-27 | Owner rulings a–d recorded as D24 (empty baseline Alembic revision, Phase 0 dependencies, 0.16 before 0.15, repo-root `.env`) | human |
| 2026-12-27 | D16–D20 accepted for choices already followed by the documents; D21–D23 proposed, with owner confirmation required before the first task that depends on each | human + opencode |
| 2027-01-01 | D36 clarified (particle rule, `#15846e`, font fallbacks); D23 removed; D38 records the local-first vertical-slice reset (no Procrastinate/SeaweedFS/Redis/MinIO/PyTorch/Helm; PostgreSQL 3.12, TS ~6.0.2) | human + opencode |
| 2027-01-01 | D36 clarified (particle rule, `#15846e`, font fallbacks); D23 removed; D38 records the local-first vertical-slice reset (no Procrastinate/SeaweedFS/Redis/MinIO/PyTorch/Helm; PostgreSQL 3.12, TS ~6.0.2) | human + opencode |
| 2026-12-27 | Aligned the four root documents: numbered decision references replace historical numbering, task 0.1 verifies required content, dataset licences recorded in Section 6 | opencode |
| 2026-12-27 | D16–D22 accepted (D21/D22 for D30/D32); owner technology rulings D25–D34 recorded (Procrastinate/PostgreSQL, no Redis, SeaweedFS, `@hey-api/openapi-ts@0.99.0` + TS `~6.0.2`, oxlint, `@xyflow/react` + `@dagrejs/dagre`, compiled rules, runtime security, supply chain, root `frontend.md` authority); D6 superseded by D25; D13/D24 amended by D30/D28; D15 designation superseded by D34 | human + opencode |
| 2026-12-27 | D35 — owner rulings on LLM input (stats-only default, audited per-source opt-in masked samples), audit scope (metadata only), `sqlglot` validation of all tool SQL at compile time and before execution including `mcp_runtime`, and deletion of the four listed Markdown files; D12 masking wording amended; `.vs/` ignored; `README.md` uses `uv sync --locked` and `npm ci` | human + opencode |
| 2026-12-28 | D37 — accepted dedicated MkDocs Material documentation site in `docsite/` with `mkdocs.yml` and `.github/workflows/docs.yml` deploying to `gh-pages`; mineral-and-slate docs palette, exact-pinned docs tooling | human + opencode |
