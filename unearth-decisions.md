# unearth-decisions.md — Unearth

> **File: `unearth-decisions.md` (repository root).** Written 2026-12-07 as recommended defaults; D1–D20 and D24 are accepted, D21–D23 are proposed. **Accepted decisions become binding when accepted by the owner.**
> Agents: treat every accepted decision here as approved and do not re-ask. Ask before the first task that depends on a proposed decision. If a decision turns out wrong, stop and report it (do not work around it). The owner changes a decision by editing this file and adding a dated line to the change log (end of file).
> These close the historical conflicts in `WORKFLOW.md` Section 1. Library versions are **not** decided here: the agent must check the installed/latest stable version and record it in `WORKFLOW.md` Section 14.

---

## 1. Summary

| ID | Decision | Short answer |
|---|---|---|
| D1 | Layout | Module-first modular monolith (`WORKFLOW.md` §4.3) — **accepted** |
| D2 | Historical numbering | Original 14 topic titles mapped to `D<n>` IDs; no separate decision files |
| D3 | Authentication | Local email + password, short-lived JWT, rotating refresh token; API keys for agents/runtime |
| D4 | Tenancy | One tenant per user in v1; `tenant_id` everywhere; Postgres RLS as backstop |
| D5 | Runtimes | Python 3.12, PostgreSQL 17, Node 22, `uv`, `npm` |
| D6 | Job queue | ARQ behind a `JobQueue` port, after a maintenance check |
| D7 | Dependencies | Approved lists per phase (Section 4) |
| D8 | Data model | Phase 1 tables defined in Section 5 |
| D9 | Demo data and ML labels | Pagila + Chinook (real, held-out) and a synthetic generator (training) |
| D10 | Semantic types | Fixed 25-label taxonomy (Section 7) |
| D11 | Numbers and formulas | Starting values with a fixed procedure to tune them (Section 8) |
| D12 | LLM usage | LiteLLM; local model by default in dev; stats-only masking by default |
| D13 | Tools and policy | Four template families, default deny (Section 9) |
| D14 | Repo state | Phase 0 starts with an inspection task (Section 10) |
| D15 | Frontend design | §22 direction approved; signature + subtle craft motion; Schibsted Grotesk + Spline Sans Mono; `frontend/README.md` is the approved §19 exception |
| D16 | PostgreSQL as metadata store | **accepted** (Section 2) |
| D17 | Postgres lineage before graph database | **accepted** (Section 2) |
| D18 | Sync DB in routes | **accepted** (Section 2) |
| D19 | Backend first | **accepted** (Section 2) |
| D20 | DuckDB for CSV/Excel | **accepted** (Section 2) |
| D21 | Outbox and event bus | **proposed** (Section 2); ask before the first task that depends on it |
| D22 | Signed contract bundle | **proposed** (Section 2); ask before the first task that depends on it |
| D23 | Extraction switch and feature flags | **proposed** (Section 2); ask before the first task that depends on it |
| D24 | Phase 0 owner rulings | **accepted** (Section 10) |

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

D16–D20 are accepted because the documents already follow them; D21–D23 are proposed and require owner confirmation before the first task that depends on each.

**D5 — Runtimes.** Python **3.12** (best wheel support for PyTorch, spaCy/Presidio); PostgreSQL **17**, pinned to the same major in `docker-compose.yml`, CI and Testcontainers (if 17 is unavailable in your environment, use 16 everywhere); Node 22 (README); `uv` for Python; `npm` for the frontend (README uses it). Pydantic v2, SQLAlchemy 2.x sync (D18), `psycopg` 3.

**D6 — Job queue.** Use ARQ **only if** a quick check shows it is still maintained and works with your Python version. Put it behind a `JobQueue` interface regardless. If the check fails, evaluate a PostgreSQL-backed queue (for example Procrastinate) instead, and record the result under D6 before Phase 1 task 1.2. The `jobs` table is the source of truth either way.

**D16 — PostgreSQL as metadata store.**
Status: accepted. Date: 2026-12-27
Context: the documents already specify Postgres as the metadata store (`WORKFLOW.md` §4.8, §5). Decision: one PostgreSQL instance and one Alembic history with exactly one head; one Postgres schema per module plus `platform`; blobs and files live in MinIO, never in Postgres. Source data is read through read-only connectors, and CSV/Excel files are handled in isolated per-upload DuckDB files. Consequences: `pg_dump -n <schema>` remains the future data-move path; Alembic multi-schema behaviour must be verified on the installed version before use.

**D17 — Postgres lineage before graph database.**
Status: accepted. Date: 2026-12-27
Context: lineage is already specified in Postgres (`AGENTS.md` §8, `WORKFLOW.md` §5 Phase 5). Decision: store lineage in `lineage_nodes` and `lineage_edges` (Postgres) and use NetworkX for analysis. Node types: `source_table`, `source_column`, `concept`, `tool`, `policy`, `eval`, `consumer`. Edge types: `joins_to`, `derived_from`, `used_by`, `protected_by`, `tested_by`. Use these exact names.

**D18 — Sync DB in routes.**
Status: accepted. Date: 2026-12-27
Context: the documents already use synchronous routes (`AGENTS.md` §7.1, `WORKFLOW.md` §4.9 A9, D5). Decision: FastAPI endpoints are plain `def` using synchronous SQLAlchemy 2.x sessions (`psycopg` 3); long or heavy work goes to ARQ workers. Do not introduce `async` DB code without a new decision entry. Set DB `pool_size + max_overflow` to at least the allowed concurrent route threads and test under load.

**D19 — Backend first.**
Status: accepted. Date: 2026-12-27
Context: the phase order is already fixed (`AGENTS.md` §4, `WORKFLOW.md` §5, §8.3). Decision: Phase 1 is backend only (Data in); Phase 2 adds the first frontend screens after the endpoint is in OpenAPI with typed errors and an example, lists are paginated, and demo data exists. Features are built as thin end-to-end slices.

**D20 — DuckDB for CSV/Excel.**
Status: accepted. Date: 2026-12-27
Context: the CSV/Excel path is already specified (`AGENTS.md` §7.5, §8, `WORKFLOW.md` §4.2, §5). Decision: uploaded originals go to MinIO; parsed data is loaded into an isolated per-upload DuckDB file and profiled with the same `SourceConnector` interface as SQL sources so profiling code is source-agnostic. Never load a whole file into memory; stream and sample.

**D21 — Outbox and event bus.**
Status: proposed. Date: 2026-12-27
Context: `WORKFLOW.md` §4.7 and §5 already describe module reactions. Decision: a module writes an event row to `platform.outbox_events` in the same transaction as its own change; a dispatcher (worker) delivers events to idempotent subscribers. Events are Pydantic models with `event_id`, `tenant_id`, `occurred_at`, `schema_version`. Ask before the first task that depends on this decision.

**D22 — Signed contract bundle.**
Status: proposed. Date: 2026-12-27
Context: `WORKFLOW.md` §4.9 A5 and §5 task 4.5 already specify the bundle. Decision: each approved contract version produces a signed, immutable contract bundle (JSON in MinIO) containing the semantic-map version, tools, policies, and eval refs; `mcp_runtime` loads the bundle and never reads the metadata database. Ask before the first task that depends on this decision.

**D23 — Extraction switch and feature flags.**
Status: proposed. Date: 2026-12-27
Context: `WORKFLOW.md` §4.9 A10 and §6 already describe safe, reversible extraction. Decision: feature flags and a per-module `*_client` switch (`inproc` / `http`), used only when a measured extraction trigger exists. Ask before the first task that depends on this decision.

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
| 0 | `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `psycopg[binary]`, `alembic`, `redis`, the queue library from D6, `pytest`, `httpx`, `testcontainers`, `ruff`, `mypy`, `pre-commit`, `PyJWT`, `argon2-cffi`, `opentelemetry-api`, `opentelemetry-sdk`, plus the standard Vite React-TS packages and ESLint (D24) |
| 1 | `duckdb`, `minio` (Python client), `python-multipart`, `cryptography`, `charset-normalizer` (chosen over `chardet`, which is LGPL), `presidio-analyzer` + the small English spaCy model, `sqlalchemy` drivers for MySQL/MSSQL **only when those connectors are built** |
| 2 | Frontend: `react`, `react-router`, `@tanstack/react-query`, `react-hook-form`, `zod`, `tailwindcss`, shadcn/ui, `lucide-react`, `vitest`, `@playwright/test`, `@axe-core/playwright`, `openapi-typescript` + `openapi-fetch` (small generated types + thin client) |
| 3 | `torch` (CPU), `scikit-learn`, `litellm`, `langgraph` + its Postgres checkpointer package, `pyyaml`, `faker` |
| 4 | `sqlglot`, `openfga-sdk`, the official MCP Python SDK |
| 5 | `numpy`, `scipy`, `networkx`, `sentence-transformers` (embedding drift), `reactflow` (frontend) |
| 6 | `opentelemetry-*`, `langfuse` client, k6 (external tool) |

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
- **Masking default is "stats-only":** the LLM receives column names, types, statistics and at most 5 **masked** sample values for non-PII columns; PII columns contribute no values. The gateway accepts only `MaskedPayload` (D12).
- Timeouts 30 s, 2 retries with jittered backoff, circuit breaker, cache keyed by input fingerprint, temperature 0 for deterministic tasks.
- Tests never call a live model; recorded realistic responses are used at the gateway boundary.

**D13 — Generated tools.** Phase 4 supports exactly four template families:
1. `lookup_by_key` — single row by a key column.
2. `filtered_list` — equality filters on allow-listed columns, pagination, `limit` default 50, max 100.
3. `aggregate` — `count/sum/avg/min/max` grouped by at most one allow-listed dimension.
4. `time_series` — one measure bucketed with a fixed set of date-truncation units.

Rules: parameters bound only; joins only along **confirmed** relationships and at most one hop; statement timeout 5 s; row cap 1,000; `SELECT` only; validator rejects everything else with `UNSAFE_SQL_REJECTED`. Every tool version is immutable once approved.
**Policy (OpenFGA):** default deny; types `tenant`, `user`, `agent`, `tool`; relations `can_call`, `can_view_column`; column decisions are `allow | mask | deny`; masking functions: `redact`, `last4`, `hash_prefix`, `null`. The permission tester runs these probes every time: cross-tenant request, forbidden column via parameter, prompt-injection text in a filter value, forged tenant id.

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
b. Phase 0 may add `opentelemetry-api`, `opentelemetry-sdk`, the standard Vite React-TS packages, and ESLint (D24b).
c. Task 0.16 (frontend skeleton) runs before task 0.15 (CI + pre-commit) (D24c).
d. Settings load `.env` from the repository root regardless of the working directory (D24d).

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-12-07 | Initial recommended decisions | proposed |
| 2026-12-24 | Consolidated documentation into four root files; status in `WORKFLOW.md` §14, metrics in `docs/results/` | opencode |
| 2026-12-24 | D15 — frontend design spec in `frontend/README.md`, signature + subtle craft motion, verified font packages | human + opencode |
| 2026-12-27 | Owner rulings a–d recorded as D24 (empty baseline Alembic revision, Phase 0 dependencies, 0.16 before 0.15, repo-root `.env`) | human |
| 2026-12-27 | D16–D20 accepted for choices already followed by the documents; D21–D23 proposed, with owner confirmation required before the first task that depends on each | human + opencode |
| 2026-12-27 | Aligned the four root documents: numbered decision references replace historical numbering, task 0.1 verifies required content, dataset licences recorded in Section 6 | opencode |
