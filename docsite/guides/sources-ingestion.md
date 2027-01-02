# Sources & Ingestion

**Implementation phase: Phase 1 — Data in (backend only). Planned, not yet implemented.**

Sources and ingestion turn a read-only database connection or a set of uploaded files into a profiled, catalogued source without ever writing to customer data.

---

## Connector interface

`modules/sources/connectors/base.py` defines `SourceConnector`, implemented by SQL and CSV/Excel connectors so profiling code is source-agnostic:

- `test_connection` — verify reachability and read-only role
- `list_tables` — introspect the catalog
- `describe_table` — columns, types, keys
- `sample_rows` — bounded sample
- `run a profiling aggregate` — sampling/aggregate queries, never whole-table scans

Identifiers come from the introspected catalog and are quoted via the dialect; values are bound as parameters. SQL strings are never built with f-strings from user, file or LLM input (`AGENTS.md` §7.3). Statement timeouts and row limits are set on every source query.

---

## SQL sources

Read-only connections to PostgreSQL, MySQL and SQL Server through a dedicated read-only role. On connect, set read-only/transaction options where the dialect supports it, and verify in tests that `INSERT`/`UPDATE`/`DELETE`/DDL fail. Source credentials are encrypted at rest with AES-GCM via `core/secrets.py` (`key_id` stored with ciphertext); the API returns only "set / not set" (D3, A7).

---

## CSV and Excel uploads

```mermaid
flowchart LR
    UP["Streaming upload<br/>size / extension / content-type limits"] --> S3[("SeaweedFS, S3 API<br/>original file")]
    S3 --> SNIFF["Sniff encoding, delimiter, header"]
    SNIFF --> DUCK[("Isolated per-upload DuckDB file<br/>memory / threads capped")]
    DUCK --> PROF["Same profiling code as SQL sources"]
```

- Stream uploads to SeaweedFS (S3 API via the `minio` Python client, D26); never read the whole file into memory.
- Detect encoding and delimiter with a sniffer; never assume UTF-8 or comma. Test wrong encoding, mixed date formats, quoted newlines and formula-injection cells (`=`, `+`, `-`, `@`).
- Treat cells beginning with `=`, `+`, `-`, `@` as CSV-injection risks and sanitize on any export.
- Parse into a per-upload isolated DuckDB file (D20) so both paths share one `SourceConnector` interface.
- Multi-file uploads discover candidate foreign keys through value-overlap (inclusion dependency) and present them as **suggestions with evidence**, not facts.

---

## API surface (planned)

`POST /sources`, `POST /sources/{id}/test`, `POST /uploads`, `GET /profiles/{id}`, `GET /jobs/{id}`. Actions that start background work return `202 Accepted` with a job id; list endpoints are paginated. See [API Error Taxonomy](../reference/error-taxonomy.md).

