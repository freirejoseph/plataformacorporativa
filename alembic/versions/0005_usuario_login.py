"""common username credential

Revision ID: 0005_usuario_login
Revises: 0004_portal_launch_tickets
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0005_usuario_login"
down_revision = "0004_portal_launch_tickets"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("usuarios")}
    if "usuario_login" not in columns:
        op.add_column("usuarios", sa.Column("usuario_login", sa.Text(), nullable=True))
    indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes("usuarios")}
    if "idx_usuarios_login" not in indexes:
        op.create_index(
            "idx_usuarios_login",
            "usuarios",
            ["usuario_login"],
            unique=True,
            sqlite_where=sa.text("usuario_login IS NOT NULL"),
        )


def downgrade() -> None:
    op.drop_index("idx_usuarios_login", table_name="usuarios")
    with op.batch_alter_table("usuarios") as batch_op:
        batch_op.drop_column("usuario_login")
