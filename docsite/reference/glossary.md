# Domain Glossary

Use these exact terms; do not introduce synonyms such as "schema map", "rule" or "check" for them (`AGENTS.md` §6).

| Term | Meaning |
|---|---|
| **Source** | A connected database or an uploaded file set |
| **Upload** | A single uploaded file (CSV/Excel/PDF) |
| **Profile** | Measured facts about a source: stats, distributions, keys, relationships (no meaning yet) |
| **Evidence** | A concrete fact supporting a meaning (sample values, join overlap, doc excerpt, name pattern) |
| **Concept** | A business meaning (e.g., "customer credit hold flag") |
| **Semantic map** | Approved mapping from tables/columns to concepts, with versions |
| **Confidence** | Calibrated score from classifier + verifier agreement |
| **Review** | Human approval/correction of a proposed meaning |
| **Tool** | A typed, parameterised, read-only operation generated from the semantic map |
| **Contract** | The versioned bundle: semantic map + tools + policies + evals |
| **Policy** | Rules for who may see which rows/columns (compiled allow/mask/deny + masking) |
| **Eval** | An automated test (question + expected result/behaviour) for tools |
| **Drift** | A change in schema or data that may invalidate meaning/tools |
| **Impact** | The set of tools/policies/evals affected by a change (from lineage) |
| **Lineage** | Directed graph: source → column → concept → tool → policy/eval → consumer |
| **Tenant** | An isolated customer workspace |
| **Job** | A background task with status (`queued`, `running`, `succeeded`, `failed`, `cancelled`) |

## UI labels (`AGENTS.md` §22.8)

| Internal term | UI label |
|---|---|
| Semantic map | Data dictionary |
| Concept | Meaning |
| Evidence | Evidence |
| Contract | Data contract |
| Drift event | Change detected |
| Tool (status `unsafe`) | Paused (data changed) |
| Review | Review |
