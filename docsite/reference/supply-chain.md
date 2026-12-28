# Supply-Chain Policy

From **D33** (accepted) and `AGENTS.md` §15.

## Locked installs

- Commit lockfiles **with hashes**: `backend/uv.lock` and `frontend/package-lock.json`.
- CI uses `uv sync --locked` and `npm ci` (see `.github/workflows/ci-backend.yml` and `ci-frontend.yml`).
- The documentation deploy workflow exact-pins `mkdocs` and `mkdocs-material`.

## 14-day rule

Do not adopt a release younger than **14 days** unless it is a security fix. Choose package versions at install time and record the installed versions in `WORKFLOW.md` §14 rather than hardcoding them into decision documents.

## `litellm` exact pin

`litellm` **1.82.7** and **1.82.8** were compromised (a credential-stealing release sending data to `models.litellm.cloud`). Pin an exact, later safe `litellm` version selected under the 14-day rule; never use a caret/compatible range for `litellm` and never install `1.82.7` or `1.82.8`.

## Related dependency decisions

| Decision | Rule |
|---|---|
| D25 | Procrastinate on PostgreSQL; Redis removed from runtime, Compose, config and tests |
| D26 | SeaweedFS server (Apache-2.0) + `minio` Python client (Apache-2.0), S3 API |
| D27 | `@hey-api/openapi-ts@0.99.0` + app TypeScript `~6.0.2`; `openapi-typekit` excluded |
| D28 | `oxlint`; no ESLint |
| D29 | `@xyflow/react` + `@dagrejs/dagre`; not `reactflow` v11 |
| D31 | LangGraph + `langgraph-checkpoint-postgres`, PyTorch CPU, LiteLLM, Ollama |

No new dependency is added without asking; when asked, state why, the standard-library or existing-stack alternative, licence, and maintenance health (`AGENTS.md` §2.3).
