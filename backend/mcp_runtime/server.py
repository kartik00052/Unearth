"""Streamable HTTP MCP server exposing compiled read-only tools."""

from collections.abc import Awaitable, Callable
from typing import Any

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from sqlalchemy import select
from starlette.applications import Starlette

from app.core.errors import AuthRequiredError
from app.core.security import AuthContext, decode_token
from app.db.models import Tool
from app.db.session import SessionLocal
from app.services import enforcement
from app.services.audit import record_audit


def _auth_from_headers(ctx: Context) -> AuthContext:
    request = getattr(ctx.request_context, "request", None)
    headers = request.headers if request is not None else {}
    auth = headers.get("authorization") or headers.get("Authorization") or ""
    if not auth.lower().startswith("bearer "):
        raise AuthRequiredError("MCP authentication requires Authorization: Bearer <token>")
    return decode_token(auth[7:].strip())


def _register_tools(server: MCPServer) -> None:
    with SessionLocal() as session:
        tools = list(
            session.execute(select(Tool).where(Tool.status == "approved").order_by(Tool.created_at.desc()))
            .scalars()
            .all()
        )
    seen: set[str] = set()
    for tool in tools:
        if tool.name in seen:
            continue
        seen.add(tool.name)
        tool_id = tool.id
        description = tool.description
        annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)

        def make_handler(tid: str) -> Callable[..., Awaitable[dict[str, Any]]]:
            async def handler(
                cst_id: str | None = None,
                acct_id: str | None = None,
                limit: int = 100,
                ctx: Context | None = None,
            ) -> dict[str, Any]:
                if ctx is None:
                    raise AuthRequiredError("MCP request context is required")
                user = _auth_from_headers(ctx)
                params: dict[str, Any] = {"limit": limit}
                if cst_id is not None:
                    params["cst_id"] = cst_id
                if acct_id is not None:
                    params["acct_id"] = acct_id
                with SessionLocal() as db:
                    result = enforcement.execute_tool(db, user.tenant_id, tid, params, user.role)
                    record_audit(
                        db,
                        tenant_id=user.tenant_id,
                        actor_id=user.user_id,
                        action="mcp.tool_call",
                        object_type="tool",
                        object_id=tid,
                        outcome="succeeded",
                        metadata={"contract_version": result.contract_version, "row_count": result.row_count},
                    )
                    db.commit()
                return {
                    "contract_version": result.contract_version,
                    "policy_decision_id": result.policy_refs[0] if result.policy_refs else "default-deny",
                    "tool_name": result.tool_name,
                    "row_count": result.row_count,
                    "rows": result.rows,
                    "masked_columns": result.masked_columns,
                }

            return handler

        server.add_tool(
            make_handler(tool_id),
            name=tool.name,
            title=tool.name,
            description=description,
            annotations=annotations,
        )


def create_mcp_app() -> Starlette:
    server = MCPServer(
        name="unearth",
        instructions="Read-only, contract-compiled tools. Credentials are supplied via Authorization: Bearer <token>.",
    )
    _register_tools(server)
    return server.streamable_http_app(
        streamable_http_path="/mcp",
        transport_security=TransportSecuritySettings(
            allowed_hosts=["localhost:*", "127.0.0.1:*", "testserver"],
            allowed_origins=["http://localhost:*", "http://127.0.0.1:*", "http://testserver"],
        ),
    )
