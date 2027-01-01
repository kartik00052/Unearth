"""Compile approved ODCS fields into immutable, parameterized read-only tools."""

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import uuid4

import sqlglot
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlglot import exp

from app.core.errors import ConflictError, NotFoundError, UnsafeSQLError
from app.db.models import Contract, ContractField, SchemaSnapshot, Tool
from app.schemas import ToolResponse

ALLOWED_STATEMENTS = (exp.Select,)


def validate_sql(sql: str, allowed_tables: set[str], allowed_columns: set[str]) -> None:
    """Validate a single SELECT statement against catalog-derived allow-lists."""
    if "--" in sql or "/*" in sql or ";" in sql.rstrip(";"):
        raise UnsafeSQLError("Comments, stacked statements, or multiple statements are not allowed")
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except Exception as exc:
        raise UnsafeSQLError("SQL could not be parsed") from exc
    if len(statements) != 1 or statements[0] is None:
        raise UnsafeSQLError("Exactly one SELECT statement is required")
    tree = statements[0]
    if not isinstance(tree, ALLOWED_STATEMENTS):
        raise UnsafeSQLError("Only SELECT statements are allowed")
    for node in tree.walk():
        if isinstance(node, (exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Alter, exp.Command, exp.Union, exp.Subquery, exp.Star)):
            raise UnsafeSQLError("Unsafe SQL construct rejected")
        if isinstance(node, exp.Table):
            name = node.name
            if name not in allowed_tables:
                raise UnsafeSQLError("Table is not in the approved catalog allow-list")
        if isinstance(node, exp.Column):
            name = node.name
            if name not in allowed_columns:
                raise UnsafeSQLError("Column is not in the approved catalog allow-list")


def build_select_sql(
    table: str,
    select_exprs: Sequence[exp.Expression],
    where: exp.Expression | None,
    limit: int,
    dialect: str = "postgres",
) -> str:
    tree = exp.Select(expressions=select_exprs).from_(
        exp.Table(this=exp.to_identifier(table, quoted=True))
    )
    if where is not None:
        tree = tree.where(where)
    tree = tree.limit(exp.Literal.number(limit))
    return tree.sql(dialect=dialect)


def tool_to_response(tool: Tool) -> ToolResponse:
    return ToolResponse(
        id=tool.id,
        source_id=tool.source_id or "",
        contract_id=tool.contract_id,
        name=tool.name,
        description=tool.description,
        table_name=tool.table_name or "",
        sql_template=tool.sql_template,
        input_schema=tool.params_jsonb,
        allowed_columns=tool.allowed_columns_jsonb,
        status=tool.status,
        created_at=tool.created_at,
    )


def compile_tools(session: Session, tenant_id: str, contract_id: str) -> list[ToolResponse]:
    contract = session.execute(
        select(Contract).where(Contract.tenant_id == tenant_id, Contract.id == contract_id)
    ).scalar_one_or_none()
    if contract is None:
        raise NotFoundError("Contract not found")
    if contract.status != "approved":
        raise ConflictError("Only an approved contract can be compiled into tools")
    snapshot = session.execute(
        select(SchemaSnapshot)
        .where(SchemaSnapshot.tenant_id == tenant_id, SchemaSnapshot.source_id == contract.source_id)
        .order_by(SchemaSnapshot.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()
    if snapshot is None:
        raise NotFoundError("No schema snapshot exists for this source")

    fields = list(
        session.execute(
            select(ContractField).where(ContractField.contract_id == contract.id)
        ).scalars().all()
    )
    by_table: dict[str, list[ContractField]] = {}
    for f in fields:
        by_table.setdefault(f.table_name, []).append(f)

    existing = list(
        session.execute(
            select(Tool).where(
                Tool.tenant_id == tenant_id,
                Tool.contract_id == contract.id,
            )
        ).scalars().all()
    )
    if existing:
        return [tool_to_response(t) for t in existing]

    created: list[Tool] = []
    for table, table_fields in sorted(by_table.items()):
        catalog_cols = snapshot.snapshot_json.get(table, {})
        allowed = [f.column_name for f in table_fields if f.column_name in catalog_cols]
        if not allowed:
            continue
        key_col = next((c for c in allowed if c.lower().endswith("_id")), allowed[0])
        expressions = [exp.column(c, quoted=True) for c in allowed]
        sql = build_select_sql(
            table,
            expressions,
            exp.EQ(
                this=exp.column(key_col, quoted=True),
                expression=exp.Placeholder(this="key"),
            ),
            200,
        )
        validate_sql(sql, set(snapshot.snapshot_json.keys()), set(allowed) | {key_col})
        tool = Tool(
            id=str(uuid4()),
            tenant_id=tenant_id,
            source_id=contract.source_id,
            contract_id=contract.id,
            name=f"read_{table}",
            description="Read approved columns from " + table + " with an optional key filter",
            table_name=table,
            key_column=key_col,
            sql_template=sql,
            params_jsonb={
                "type": "object",
                "properties": {
                    "key": {"type": ["string", "integer"], "description": f"Value of {key_col}"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                },
                "additionalProperties": False,
            },
            allowed_columns_jsonb=allowed,
            status="approved",
            created_at=datetime.now(UTC),
        )
        created.append(tool)
    session.add_all(created)
    session.commit()
    return [tool_to_response(t) for t in created]
