"""one-time portal launch tickets

Revision ID: 0004_portal_launch_tickets
Revises: 0003_access_dw_cache
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0004_portal_launch_tickets"
down_revision = "0003_access_dw_cache"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "portal_launch_tickets" not in inspector.get_table_names():
        op.create_table(
            "portal_launch_tickets",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("ticket_hash", sa.Text(), nullable=False, unique=True),
            sa.Column(
                "sesion_id",
                sa.Integer(),
                sa.ForeignKey("sesiones.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "usuario_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("portal_codigo", sa.Text(), nullable=False),
            sa.Column("recurso", sa.Text(), nullable=True),
            sa.Column(
                "return_to",
                sa.Text(),
                nullable=False,
                server_default="/portal-corporativo/",
            ),
            sa.Column("issued_at", sa.Text(), nullable=False),
            sa.Column("expires_at", sa.Text(), nullable=False),
            sa.Column("consumed_at", sa.Text(), nullable=True),
        )
    indexes = {
        index["name"] for index in sa.inspect(op.get_bind()).get_indexes("portal_launch_tickets")
    }
    if "idx_launch_tickets_expiry" not in indexes:
        op.create_index(
            "idx_launch_tickets_expiry",
            "portal_launch_tickets",
            ["expires_at", "consumed_at"],
        )


def downgrade() -> None:
    op.drop_table("portal_launch_tickets")
