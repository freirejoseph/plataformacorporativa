# Backend - Accesos y Menues

Backend del tablero madre y del Portal Corporativo.

## Incluye

- autenticacion por cookie `HttpOnly` con CSRF
- autorizacion por permisos efectivos de usuario, grupo y rol
- administracion de usuarios, roles, grupos, menus, modulos, opciones y portales
- sesiones con TTL, rotacion, revocacion y auditoria
- Portal Corporativo filtrado por permisos
- integracion gradual con SECURITY-AI
- piloto persistente de Compras

## Arranque

```bash
python apps/accesos-menues/backend/main.py
```

## Pruebas

```powershell
py -3.12 -m pytest -q
```
