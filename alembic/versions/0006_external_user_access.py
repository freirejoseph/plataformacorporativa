"""external portal access data per user

Revision ID: 0006_external_user_access
Revises: 0005_usuario_login
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0006_external_user_access"
down_revision = "0005_usuario_login"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "usuario_accesos_externos" not in inspector.get_table_names():
        op.create_table(
            "usuario_accesos_externos",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column(
                "usuario_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("sistema", sa.Text(), nullable=False),
            sa.Column("usuario_externo", sa.Text(), nullable=True),
            sa.Column("clave_cifrada", sa.Text(), nullable=True),
            sa.Column("perfil", sa.Text(), nullable=True),
            sa.Column("url_acceso", sa.Text(), nullable=True),
            sa.Column("notas", sa.Text(), nullable=True),
            sa.Column("estado", sa.Text(), nullable=False, server_default="ACTIVO"),
            sa.Column("actualizado_en", sa.Text(), nullable=False),
            sa.UniqueConstraint(
                "usuario_id",
                "sistema",
                name="uq_external_access_user_system",
            ),
        )
    indexes = {
        index["name"] for index in sa.inspect(op.get_bind()).get_indexes("usuario_accesos_externos")
    }
    if "idx_external_access_user" not in indexes:
        op.create_index(
            "idx_external_access_user",
            "usuario_accesos_externos",
            ["usuario_id"],
        )


def downgrade() -> None:
    op.drop_table("usuario_accesos_externos")
