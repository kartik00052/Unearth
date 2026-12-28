# Roadmap & Phase Status

Synced from [`WORKFLOW.md` §14](https://github.com/kartik00052/Unearth/blob/main/WORKFLOW.md) (last updated 2026-12-27 by opencode) and [`AGENTS.md` §4](https://github.com/kartik00052/Unearth/blob/main/AGENTS.md). **Do not start Phase N+1 until the human marks Phase N complete in `WORKFLOW.md` §14.**

**Current phase: 0 — Foundations.** In progress: none claimed.

---

## Phase overview

| Phase | Deliverables (from `AGENTS.md` §4) | Status |
|---|---|---|
| 0 | Foundations: skeleton, Compose, config, health, one baseline Alembic revision, first test, CI, pre-commit, empty Vite app | **Current** |
| 1 | Data in (backend only): models, connectors, ingestion, profiling, Procrastinate worker, job status API | Planned |
| 2 | First screens: design tokens, generated API client, app shell, sources/upload, profile screens, job polling | Planned |
| 3 | Meaning inference + review: ground truth, PyTorch classifier, calibration, LLM gateway, LangGraph, review UI | Planned |
| 4 | Tools, policy, MCP: compiler, 4 SELECT-only templates, `sqlglot`, compiled rules, generated REST + MCP, permission tester | Planned |
| 5 | Evals, drift, lineage: Promptfoo export, drift snapshots, PSI/KS/embedding drift, impact analysis, alerts, React Flow | Planned |
| 6 | Production readiness: reports, OTel + Langfuse + Grafana, Kubernetes + Helm, load tests, runbook, e2e, demo | Planned |
| 7 | Microservice extraction (only with a measured trigger; `WORKFLOW.md` §6) | Not opened |

---

## Done (from `WORKFLOW.md` §14)

- **2026-12-24:** Task 0.0 inspection — read root Markdown files and key repo files; confirmed clean tree on `main` at `4b9d8cf`; compared repo state against Phase 0 and catalogued gaps.
- **2026-12-24:** Removed the interim documentation directory and root status file per human instruction; consolidated status in `WORKFLOW.md` §14, decisions in `unearth-decisions.md`, setup/commands in `README.md`, script metrics in `docs/results/`.
- **2026-12-24:** Audited root docs against the human-updated `AGENTS.md` and corrected all documentation references; finalized frontend design decision (D15), verified `@fontsource/schibsted-grotesk@5.3.1` and `@fontsource/spline-sans-mono@5.3.1` (OFL-1.1) via `npm view`.
- **2026-12-27:** Documentation alignment — mapped historical decision numbers to `D<n>` IDs, added D16–D23, recorded owner rulings as D24, replaced task 0.1 with a content check, reordered 0.16 before 0.15, applied repo-root `.env` rule, normalized root filename casing.
- **2026-12-27:** Technology decisions — D21/D22 accepted, D25–D34 accepted; D6 superseded by D25; D13/D24 amended by D30/D28; D15 designation superseded by D34.
- **2026-12-27:** Documentation drift fixes — recorded D35, deleted `frontend/README.md`, `contracts/README.md`, `backend/ml/README.md`, `backend/ml/datasets/sources.md`; added `.vs/` to `.gitignore`; switched `README.md` to `uv sync --locked` and `npm ci`.

## Next up (ordered)

1. Human confirmation on **D23** before the first task that depends on it, and `unearth-decisions.md` §11 remaining inputs (Pagila/Chinook licences, LLM access); align `scripts/check_structure.py` with the accepted module-first layout (D1).
2. Tasks 0.1–0.17 (0.16 before 0.15, D24) — tooling config, settings, errors, logging/request context, DB base/session, app factory + health, Alembic, platform stubs, architecture test, unit tests, scripts, local infra, Makefile, frontend skeleton, CI, observability hook.
3. Phase 1 — Data in (backend only): `platform/jobs`, `identity`, `audit`, `sources`, `profiling`.

## Blockers / questions for the human

- D1–D22, D24, D25–D37 are accepted; **D23 is proposed** and needs owner confirmation before the first task that depends on it.
- D1 (module-first `app/modules/`) conflicts with the existing layered layout and `scripts/check_structure.py`; confirm before restructuring.
- `unearth-decisions.md` §11 remaining items: confirm Pagila/Chinook licences and LLM access (local Ollama vs hosted). Hand-labelling `demo/ground_truth.yaml` is the human's job in Phase 3.

## Known issues (found, not fixed)

- `backend/pyproject.toml` targets `>=3.11` / `py311` while `backend/.python-version` is `3.12`, mypy targets `3.12`, and D5 requires `3.12`.
- `.env.example` lacks `UNEARTH_MASTER_KEY` and JWT/refresh secrets required by D3; `backend/app/core/config.py` uses plain `str`, not `SecretStr`, and still has `REDIS_URL` / `MINIO_*` names opposed by D25/D26.
- `Makefile` lacks `client`, `up`, `down`, `migrate`; `frontend/package.json` uses `oxlint` and lacks Phase 2 design libraries; `frontend/src/index.css` is Vite template styling violating `AGENTS.md` §22.2–22.3.
- `backend/alembic/versions/` is empty; old migrations exist only in `backend/alembic-placeholder-backup/versions/`.
- `scripts/check_structure.py` expects stale paths (`frontend/src/app/App.tsx`, `infra/helm/archaeologist/Chart.yaml`) and the old layered backend layout + `arq_worker`, contradicting D1 and D25.
- Phase 0 verification commands were **NOT RUN** during the 2026-12-27 documentation pass (see [Getting Started](../getting-started.md) for the commands).
