# Profiling & PII

**Implementation phase: Phase 1 — Data in (backend only). Planned, not yet implemented.**

Profiling produces measured facts about a source — **no meanings** — and is the foundation for every downstream inference. Wrong numbers here poison the whole system.

---

## What a profile stores

`Profile` records measured facts only:

- Counts, distinct counts, null rates, min/max, top values (masked when PII), type guesses and distribution summaries.
- Key candidates and relationship (candidate foreign key) candidates with overlap evidence.
- PII flags per column.

Sampling is deterministic given a seed; sampled statistics are labelled as estimates with the sample size recorded (`AGENTS.md` §21.5). Profiling uses aggregate queries and sampling — never loads whole tables into memory. One bad table or column is recorded as a failure for that item and does not abort the whole run (§21.9).

Statistics are tested against values computed independently (plain Python or DuckDB on a hand-checkable dataset), covering empty tables, all nulls, single rows, constant and high-cardinality columns, mixed types, unicode, very long strings, huge numbers and dates in multiple formats.

---

## Relationship discovery

Multi-file and multi-table relationships are discovered through **value-overlap (inclusion dependency)**: for each candidate pair of key-like columns, measure how many distinct values in one appear in the other. Candidates are surfaced as suggestions with their overlap evidence, never as facts. Tests use known true foreign keys plus known false lookalikes (for example two unrelated integer ID columns) and report precision from a script.

---

## PII detection and privacy

Presidio (with spaCy) flags PII columns during profiling. Privacy rules (`AGENTS.md` §7.4, D35a):

- **Mask before anything leaves the backend toward an LLM.** The gateway accepts only `MaskedPayload`, produced by `policy.masking` (A6).
- Default is **stats-only**: column names, types and statistics, with no sample values.
- Masked samples are off by default, enabled per source, at most five masked values per non-PII column, and each opt-in is audited (metadata only, no values).
- Raw customer values are never written to logs, traces, committed eval fixtures or prompts stored for analytics.

---

## Execution

Profiling runs in idempotent, resumable Procrastinate jobs on PostgreSQL (D25), not in request handlers. A `SourceProfiled` event is written to `platform.outbox_events` in the same transaction as the profile change (D21) and delivered to idempotent subscribers such as semantic inference.

