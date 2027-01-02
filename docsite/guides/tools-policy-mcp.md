# Tools, Policy & MCP Runtime

**Implementation phase: Phase 4 — Tools, policy, MCP. Planned, not yet implemented.**

Approved meaning is compiled into typed, parameterised, read-only tools inside a signed contract bundle that `mcp_runtime` can enforce near customer data.

---

## Four tool template families (D13)

Exactly four `SELECT`-only families are supported:

| Family | Shape |
|---|---|
| `lookup_by_key` | Single row by a key column |
| `filtered_list` | Equality filters on allow-listed columns, pagination, `limit` default 50, max 100 |
| `aggregate` | `count/sum/avg/min/max` grouped by at most one allow-listed dimension |
| `time_series` | One measure bucketed with a fixed set of date-truncation units |

Rules: parameters bound only; joins only along **confirmed** relationships and at most one hop; statement timeout 5 s; row cap 1,000; `SELECT` only. Every tool version is immutable once approved. Tool statuses: `draft`, `approved`, `unsafe`, `retired`.

All tool SQL — fixed templates included — passes through `modules/tools/domain/sql_validator.py` (`sqlglot`) at compile time and again before execution (D35c). Anything else is rejected with `UNSAFE_SQL_REJECTED`.

---

## Compiled policy (D30, OpenFGA deferred)

Default deny. Compiled allow/mask/deny rules live in the signed contract bundle behind a `PolicyEngine` Protocol; OpenFGA is deferred. Column decisions are `allow | mask | deny`; masking functions are `redact`, `last4`, `hash_prefix`, `null`. Masking is applied **inside `mcp_runtime`** (D32).

The permission tester runs adversarial probes on every change: cross-tenant request, forbidden column via parameter, prompt-injection text in a filter value, and forged tenant id. The goal is **zero leaks**.

---

## Signed bundle and runtime security (D22, D32)

```mermaid
sequenceDiagram
    participant CP as Control plane
    participant S3 as SeaweedFS (S3 API)
    participant R as mcp_runtime
    CP->>S3: write immutable contract bundle (Ed25519 + key_id)
    CP->>S3: write expiring status.json (replay-protected)
    R->>S3: poll signed status.json
    R->>R: verify signature, key_id, expiry, replay; fail closed
    R->>S3: load approved bundle and compiled rules
    R->>R: sqlglot validate + mask locally + bounded durable audit buffer
```

`mcp_runtime` runs in the customer's network with only read-only source access and the signed bundle — **no `app.modules` import, no metadata DB access**. SQL tools query the customer's read-only replica; **CSV tools are hosted by Unearth**. If the status manifest is expired, revoked or fails signature verification, the runtime refuses to serve tools (fail closed). Tool calls are written to a bounded durable audit buffer with metadata only, never raw customer values (D35b).

