# Acceso a modulos mediante ticket de lanzamiento

## Flujo

1. El Portal Corporativo valida la sesion del usuario.
2. Al seleccionar un portal llama a `POST /api/portal/autorizar`.
3. El backend valida el permiso vigente y emite un ticket aleatorio de un solo
   uso, asociado a la sesion, usuario, portal y destino.
4. El ticket se guarda como hash y expira en 60 segundos.
5. El modulo llama a `POST /api/portal/launch/validate` con el ticket.
6. El backend revalida que la sesion siga activa y que el usuario conserve el
   acceso; despues marca el ticket como consumido.
7. El modulo recibe solo su contexto:

```json
{
  "usuario": {},
  "roles": [],
  "grupos": [],
  "portal": {},
  "accesos": [],
  "return_to": "/portal-corporativo/",
  "credential_mode": "one_time_launch_ticket"
}
```

Si el modulo ya tiene sesion de portal, puede usar
`GET /api/portal/modulo/{portal_codigo}` como alternativa para consultar
unicamente sus accesos vigentes.

## Retorno al portal

El Portal Corporativo abre cada modulo en una pestana independiente. Al cerrar
la pestana, el Portal sigue visible. Los modulos integrados incluyen un boton
`Cerrar modulo` que cierra la pestana o navega a `/portal-corporativo/` cuando
el navegador no permite cerrarla.

## Reglas de seguridad

- El ticket no contiene permisos ni identidad en claro.
- Solo se almacena el hash SHA-256 del ticket.
- Un ticket consumido, expirado o asociado a una sesion cerrada devuelve `401`.
- El destino efectivo siempre sale del catalogo del portal.
- El modulo no puede ampliar los permisos recibidos.
