"""Add catalog columns to tools for source-scoped drift checks."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "002_tool_catalog_columns"
down_revision: str | None = "001_init"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("tools", sa.Column("source_id", sa.String(36), nullable=True))
    op.add_column("tools", sa.Column("table_name", sa.String(128), nullable=True))
    op.add_column("tools", sa.Column("key_column", sa.String(128), nullable=True))
    op.create_index("ix_tools_source_id", "tools", ["source_id"])


def downgrade() -> None:
    op.drop_index("ix_tools_source_id", table_name="tools")
    op.drop_column("tools", "key_column")
    op.drop_column("tools", "table_name")
    op.drop_column("tools", "source_id")
