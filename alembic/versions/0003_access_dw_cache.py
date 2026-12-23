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

ACCESS_TRIGGER_UPDATE_COLUMNS = {
    "usuarios": "nombre, correo, estado",
    "roles": "codigo, nombre, estado",
    "grupos": "codigo, nombre, estado",
    "usuarios_roles": "",
    "usuarios_grupos": "",
    "portales": "codigo, nombre, tipo, url_base, estado",
    "modulos": "portal_id, codigo, nombre, estado",
    "menus": ("portal_id, modulo_id, menu_padre_id, codigo, nombre, " "icono, orden, estado"),
    "opciones_programa": ("menu_id, codigo, nombre, tipo, url, componente, estado"),
    "permisos_rol": "permiso",
    "permisos_usuario": "permiso",
    "permisos_grupo": "permiso",
}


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
    for table, update_columns in ACCESS_TRIGGER_UPDATE_COLUMNS.items():
        for operation in ("INSERT", "UPDATE", "DELETE"):
            if operation == "UPDATE" and not update_columns:
                continue
            trigger = f"trg_access_{table}_{operation.lower()}"
            op.execute(f"DROP TRIGGER IF EXISTS {trigger}")
            event = f"UPDATE OF {update_columns}" if operation == "UPDATE" else operation
            op.execute(f"""
                CREATE TRIGGER IF NOT EXISTS {trigger}
                AFTER {event} ON {table}
                BEGIN
                  UPDATE access_meta
                  SET version = version + 1,
                      updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                  WHERE id = 1;
                END
                """)


def downgrade() -> None:
    for table in ACCESS_TRIGGER_UPDATE_COLUMNS:
        for operation in ("INSERT", "UPDATE", "DELETE"):
            trigger = f"trg_access_{table}_{operation.lower()}"
            op.execute(f"DROP TRIGGER IF EXISTS {trigger}")
    op.execute("DROP TABLE IF EXISTS access_meta")
