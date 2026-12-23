"""user credential flags and email verification codes

Revision ID: 0007_user_credentials_and_modules
Revises: 0006_external_user_access
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0007_user_credentials_and_modules"
down_revision = "0006_external_user_access"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    user_columns = {column["name"] for column in inspector.get_columns("usuarios")}
    if "must_change_password" not in user_columns:
        op.add_column(
            "usuarios",
            sa.Column(
                "must_change_password",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
        )
    if "usuario_codigos_credencial" not in inspector.get_table_names():
        op.create_table(
            "usuario_codigos_credencial",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column(
                "usuario_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("codigo_hash", sa.Text(), nullable=False),
            sa.Column("expira_en", sa.Text(), nullable=False),
            sa.Column("usado_en", sa.Text(), nullable=True),
            sa.Column("creado_en", sa.Text(), nullable=False),
        )
    tables = set(sa.inspect(op.get_bind()).get_table_names())
    if "usuario_codigos_credencial" in tables:
        indexes = {
            index["name"]
            for index in sa.inspect(op.get_bind()).get_indexes("usuario_codigos_credencial")
        }
        if "idx_credential_codes_user" not in indexes:
            op.create_index(
                "idx_credential_codes_user",
                "usuario_codigos_credencial",
                ["usuario_id", "usado_en", "expira_en"],
            )


def downgrade() -> None:
    op.drop_table("usuario_codigos_credencial")
    with op.batch_alter_table("usuarios") as batch:
        batch.drop_column("must_change_password")
