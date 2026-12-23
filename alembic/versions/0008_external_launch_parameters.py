"""external application launch parameters

Revision ID: 0008_external_launch_parameters
Revises: 0007_user_credentials_and_modules
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0008_external_launch_parameters"
down_revision = "0007_user_credentials_and_modules"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "usuario_accesos_externos" in inspector.get_table_names():
        columns = {
            column["name"]
            for column in inspector.get_columns("usuario_accesos_externos")
        }
        additions = {
            "ejecutable": sa.Column("ejecutable", sa.Text(), nullable=True),
            "wcf": sa.Column("wcf", sa.Text(), nullable=True),
            "basedir": sa.Column("basedir", sa.Text(), nullable=True),
            "compania": sa.Column("compania", sa.Text(), nullable=True),
            "modo_completo": sa.Column(
                "modo_completo",
                sa.Integer(),
                nullable=False,
                server_default="1",
            ),
        }
        for name, column in additions.items():
            if name not in columns:
                op.add_column("usuario_accesos_externos", column)
    if "external_launch_tickets" not in inspector.get_table_names():
        op.create_table(
            "external_launch_tickets",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("token_hash", sa.Text(), nullable=False, unique=True),
            sa.Column(
                "usuario_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("sistema", sa.Text(), nullable=False),
            sa.Column("expires_at", sa.Text(), nullable=False),
            sa.Column("consumed_at", sa.Text(), nullable=True),
            sa.Column("created_at", sa.Text(), nullable=False),
        )
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "external_launch_tickets" in tables:
        indexes = {
            index["name"]
            for index in sa.inspect(op.get_bind()).get_indexes("external_launch_tickets")
        }
        if "idx_external_launch_expiry" not in indexes:
            op.create_index(
                "idx_external_launch_expiry",
                "external_launch_tickets",
                ["expires_at", "consumed_at"],
            )


def downgrade() -> None:
    op.drop_table("external_launch_tickets")
    with op.batch_alter_table("usuario_accesos_externos") as batch:
        for name in ("ejecutable", "wcf", "basedir", "compania", "modo_completo"):
            batch.drop_column(name)
