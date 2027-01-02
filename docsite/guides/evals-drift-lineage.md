# Evals, Drift & Lineage

**Implementation phase: Phase 5 — Evals, drift, lineage. Planned, not yet implemented.**

Data and schemas change silently. This stage re-validates the contract whenever a new profile snapshot differs from the last approved one.

---

## Evals

An **Eval** is an automated test — a question plus expected result/behaviour — for tools. Eval generation and runner export to **Promptfoo**; every tool gets at least typical, empty-result, boundary-value and forbidden-user cases. An eval gate (`evals-gate.yml`) fails CI when a regression is introduced (with a deliberate regression demonstrated and reverted during Phase 5).

---

## Drift detection

A drift snapshot compares a new profile to the last approved one and produces typed drift events:

- **Schema drift** — schema diff.
- **Data drift** — PSI, KS statistics and distribution summaries.
- **Embedding drift** — sentence-transformer embeddings.

`demo/inject_drift.py` injects known changes; detection precision and recall are reported by script into `docs/results/` — never invented or hand-typed.

---

## Impact analysis and lineage

Lineage is stored in Postgres (`lineage_nodes`, `lineage_edges`) and analyzed with **NetworkX** (D17); the UI renders it with `@xyflow/react` + `@dagrejs/dagre` (D29). Exact names:

| Node types | Edge types |
|---|---|
| `source_table`, `source_column`, `concept`, `tool`, `policy`, `eval`, `consumer` | `joins_to`, `derived_from`, `used_by`, `protected_by`, `tested_by` |

Impact analysis computes the **blast radius** of a change: the exact set of affected tools, policies and evals. Affected tools are flipped to **`unsafe`** (`TOOL_UNSAFE`, 409) until re-approved, evals are scheduled, and the expiring `status.json` is updated so `mcp_runtime` fails closed on revoked tools.

