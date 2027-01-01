import json

from fastapi.testclient import TestClient

from app.core.security import issue_token
from app.main import app


def _sse_payload(body: str) -> dict:
    for line in body.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    raise AssertionError("No SSE data line in response")


def test_mcp_streamable_http_lists_and_calls_compiled_tools() -> None:
    with TestClient(app) as client:
        token = issue_token("test-admin", "demo-tenant", "admin")
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
        }
        init = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2026-07-28",
                    "capabilities": {},
                    "clientInfo": {"name": "pytest", "version": "0.1"},
                },
            },
            headers=headers,
        )
        assert init.status_code == 200
        session = init.headers.get("mcp-session-id")
        assert session
        headers["mcp-session-id"] = session
        client.post("/mcp", json={"jsonrpc": "2.0", "method": "notifications/initialized"}, headers=headers)
        listed = client.post("/mcp", json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, headers=headers)
        assert listed.status_code == 200
        tools = _sse_payload(listed.text)["result"]["tools"]
        assert any(t["name"] == "read_cust" for t in tools)
        called = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "read_cust", "arguments": {"limit": 2}},
            },
            headers=headers,
        )
        assert called.status_code == 200
        result = _sse_payload(called.text)["result"]["structuredContent"]
        assert result["tool_name"] == "read_cust"
        assert result["contract_version"] >= 1
        assert result["policy_decision_id"].startswith("admin:")
        assert result["row_count"] == 2
