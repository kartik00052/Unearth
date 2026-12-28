# API Error Taxonomy

Typed exceptions from `backend/app/core/errors.py` are mapped by one global handler to:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "What happened and what to do next.",
    "details": null
  }
}
```

Extend these codes only via a decision entry (`AGENTS.md` §21.10, `WORKFLOW.md` §8.4). Messages never include stack traces, SQL text with values, or connection strings.

| Code | HTTP | When |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Input fails schema validation |
| `NOT_FOUND` | 404 | Resource missing or not visible to this tenant |
| `CONFLICT` | 409 | Duplicate or version clash |
| `AUTH_REQUIRED` / `PERMISSION_DENIED` | 401 / 403 | Not signed in / not allowed |
| `SOURCE_UNREACHABLE` / `SOURCE_AUTH_FAILED` | 502 / 400 | Cannot connect / bad credentials |
| `UNSAFE_SQL_REJECTED` | 400 | Validator blocked a statement |
| `FILE_REJECTED` | 400 / 413 | Type, size, or content check failed |
| `LLM_UNAVAILABLE` / `LLM_INVALID_OUTPUT` | 503 / 502 | Gateway down / output failed schema after retries |
| `TOOL_UNSAFE` | 409 | Tool blocked by drift until re-approved |
| `JOB_FAILED` | 200 (job state) | Background job ended in failure; details in the job record |

## Endpoint conventions

- Plural resource names, verb implied by HTTP method; actions that start work return `202` + job id.
- AuthN dependency on every route except `/api/v1/health`; AuthZ in the service layer; `tenant_id` comes from the auth context, never the request body.
- Response models declared explicitly; no ORM objects or raw dicts returned.
- Pagination (`limit`, `cursor` or `page`) with a maximum limit on every list endpoint.
- Audit record written per `AGENTS.md` §7.6 (D35b) for every request returning customer-derived data, tool call, approval and policy change — metadata only, never values.
