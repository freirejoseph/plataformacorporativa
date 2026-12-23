# Compras

Primer tablero de negocio de la plataforma.

## Primer corte funcional

- proveedores con codigo, razon social, RUC y estado
- ordenes de compra con proveedor, responsable, fecha, monto, moneda y estado
- transiciones controladas `BORRADOR -> APROBADA -> RECIBIDA` y cancelacion
- permisos separados `OP_COMPRAS_VER` y `OP_COMPRAS_GESTION`
- lectura, alta y cambios auditados

El tablero se publica en:

- `/apps/compras/frontend/index.html`

El contrato funcional completo permanece en `SKILL_compras/SKILL.md`. Este
primer corte no declara integraciones productivas con SYSPRO ni aprobaciones
multinivel que aun no tienen reglas de negocio aprobadas.
