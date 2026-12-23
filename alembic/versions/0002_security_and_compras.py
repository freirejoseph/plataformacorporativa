"""security session fields and compras pilot tables

Revision ID: 0002_security_and_compras
Revises: 0001_initial
Create Date: 2026-12-22 00:00:00
"""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0002_security_and_compras"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def column_names(table_name: str) -> set[str]:
    inspector = sa.inspect(op.get_bind())
    return {column["name"] for column in inspector.get_columns(table_name)}


def table_names() -> set[str]:
    return set(sa.inspect(op.get_bind()).get_table_names())


def index_names(table_name: str) -> set[str]:
    inspector = sa.inspect(op.get_bind())
    return {index["name"] for index in inspector.get_indexes(table_name)}


def upgrade() -> None:
    if "csrf_token" not in column_names("sesiones"):
        op.add_column("sesiones", sa.Column("csrf_token", sa.Text(), nullable=True))

    menu_columns = {
        "url": sa.Column("url", sa.Text(), nullable=True),
        "componente": sa.Column("componente", sa.Text(), nullable=True),
        "abre_nueva_pestana": sa.Column(
            "abre_nueva_pestana",
            sa.Integer(),
            server_default="0",
            nullable=True,
        ),
        "requiere_log": sa.Column(
            "requiere_log",
            sa.Integer(),
            server_default="1",
            nullable=True,
        ),
    }
    existing_menu_columns = column_names("menus")
    for name, column in menu_columns.items():
        if name not in existing_menu_columns:
            op.add_column("menus", column)

    tables = table_names()
    if "compras_proveedores" not in tables:
        op.create_table(
            "compras_proveedores",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("codigo", sa.Text(), nullable=False, unique=True),
            sa.Column("nombre", sa.Text(), nullable=False),
            sa.Column("ruc", sa.Text(), nullable=True),
            sa.Column("estado", sa.Text(), nullable=False, server_default="ACTIVO"),
            sa.Column("fecha_creacion", sa.Text(), nullable=False),
        )
    if "compras_ordenes" not in tables:
        op.create_table(
            "compras_ordenes",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("numero", sa.Text(), nullable=False, unique=True),
            sa.Column(
                "proveedor_id",
                sa.Integer(),
                sa.ForeignKey("compras_proveedores.id"),
                nullable=False,
            ),
            sa.Column(
                "solicitante_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id"),
                nullable=False,
            ),
            sa.Column("fecha_emision", sa.Text(), nullable=False),
            sa.Column("fecha_entrega", sa.Text(), nullable=True),
            sa.Column("monto_total", sa.Float(), nullable=False),
            sa.Column("moneda", sa.Text(), nullable=False, server_default="USD"),
            sa.Column("estado", sa.Text(), nullable=False, server_default="BORRADOR"),
        )

    if "idx_compras_ordenes_proveedor" not in index_names("compras_ordenes"):
        op.create_index(
            "idx_compras_ordenes_proveedor",
            "compras_ordenes",
            ["proveedor_id"],
        )
    if "idx_compras_ordenes_estado" not in index_names("compras_ordenes"):
        op.create_index(
            "idx_compras_ordenes_estado",
            "compras_ordenes",
            ["estado"],
        )


def downgrade() -> None:
    tables = table_names()
    if "compras_ordenes" in tables:
        op.drop_table("compras_ordenes")
    if "compras_proveedores" in tables:
        op.drop_table("compras_proveedores")
