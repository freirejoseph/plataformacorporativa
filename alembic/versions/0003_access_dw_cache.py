"""access version metadata and cache invalidation triggers

Revision ID: 0003_access_dw_cache
Revises: 0002_security_and_compras
Create Date: 2026-12-23 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0003_access_dw_cache"
down_revision = "0002_security_and_compras"
branch_labels = None
depends_on = None

ACCESS_TRIGGER_TABLES = (
    "usuarios",
    "roles",
    "grupos",
    "usuarios_roles",
    "usuarios_grupos",
    "portales",
    "modulos",
    "menus",
    "opciones_programa",
    "permisos_rol",
    "permisos_usuario",
    "permisos_grupo",
)


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "access_meta" not in inspector.get_table_names():
        op.create_table(
            "access_meta",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("updated_at", sa.Text(), nullable=False),
            sa.CheckConstraint("id = 1", name="ck_access_meta_singleton"),
        )
    op.execute("""
        INSERT OR IGNORE INTO access_meta (id, version, updated_at)
        VALUES (1, 1, strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        """)
    for table in ACCESS_TRIGGER_TABLES:
        for operation in ("INSERT", "UPDATE", "DELETE"):
            trigger = f"trg_access_{table}_{operation.lower()}"
            op.execute(f"""
                CREATE TRIGGER IF NOT EXISTS {trigger}
                AFTER {operation} ON {table}
                BEGIN
                  UPDATE access_meta
                  SET version = version + 1,
                      updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                  WHERE id = 1;
                END
                """)


def downgrade() -> None:
    for table in ACCESS_TRIGGER_TABLES:
        for operation in ("INSERT", "UPDATE", "DELETE"):
            trigger = f"trg_access_{table}_{operation.lower()}"
            op.execute(f"DROP TRIGGER IF EXISTS {trigger}")
    op.execute("DROP TABLE IF EXISTS access_meta")
