# Plan de integración de Plataforma Corporativa con SECURITY-AI

Fecha: 2026-12-22  
Estado: plan inicial acordado para ejecución  
Proyecto visual: `PortalesInteractivos` / Plataforma Corporativa  
Proveedor de seguridad: `D:\PROYECTOS\SECURITY-AI`

## 1. Objetivo

Convertir el Portal Corporativo en la entrada autenticada y autorizada de la
Plataforma Corporativa, mostrando únicamente los portales que corresponden al
usuario y enviando cada apertura a un destino previamente autorizado.

La interfaz seguirá desarrollándose en este repositorio. Las decisiones de
identidad, sesión, autorización y auditoría serán administradas por
SECURITY-AI.

## 2. División de responsabilidades

### PortalesInteractivos / Plataforma Corporativa

Es responsable de:

- Diseño visual del portal y de sus subportales.
- Presentación de tarjetas, menús y estados de interfaz.
- Consumo del contexto de seguridad mediante su propio backend.
- Envío de solicitudes de autorización antes de abrir un portal.
- Mantener cada aplicación protegida aun cuando el usuario escriba su URL
  directamente.
- No almacenar contraseñas ni convertir al frontend en la autoridad de permisos.

No es responsable de:

- Emitir sesiones propias.
- Decidir permisos en JavaScript.
- Guardar tokens de sesión en `localStorage`.
- Confiar en parámetros como `usuario`, `rol`, `permisos` o `destino`
  recibidos desde la URL.
- Aceptar redirecciones arbitrarias suministradas por el navegador.

### SECURITY-AI

Será el plano de control de seguridad y asumirá:

- Integración con el proveedor de identidad corporativo.
- Creación y revocación de sesiones.
- Resolución de roles, grupos y permisos.
- Catálogo central de portales autorizados y sus destinos.
- Decisión de autorización antes de abrir un portal.
- Auditoría de inicios de sesión, navegación y denegaciones.
- Aplicación de denegación por defecto.

SECURITY-AI conservará su garantía de solo lectura respecto de Microsoft 365 y
Graph. La gestión de sus propios usuarios, políticas, sesiones y auditoría de
accesos se mantendrá en un dominio separado y no habilitará escrituras contra
los sistemas Microsoft auditados.

## 3. Decisión de identidad propuesta

La opción recomendada es autenticar con **Microsoft Entra ID** y no construir un
segundo sistema corporativo de contraseñas:

```text
navegador
  -> Entra ID: autenticación, MFA y política de acceso
  -> SECURITY-AI: sesión, autorización y auditoría
  -> Plataforma Corporativa: interfaz y navegación
  -> portal destino: validación nuevamente antes de acceder
```

SECURITY-AI no sustituirá la validación criptográfica de Entra ID. Validará la
identidad emitida, relacionará al usuario con una política y generará una sesión
controlada por la plataforma.

El inicio de sesión local actual de `accesos-menues` podrá mantenerse
temporalmente como compatibilidad de desarrollo. No debe ser la autoridad final
de autenticación en una publicación accesible al exterior.

## 4. Regla central de autorización

Toda decisión se aplicará en el servidor con el siguiente orden:

1. Una denegación explícita prevalece sobre cualquier permiso.
2. Permiso individual del usuario.
3. Permiso del grupo.
4. Permiso del rol.
5. Denegación por defecto.

Un portal, tarjeta o botón oculto en la interfaz no concede ni demuestra acceso.
El portal de destino debe validar otra vez usuario, sesión y permiso.

## 5. Contrato inicial entre proyectos

La Plataforma no llamará directamente a la API administrativa de SECURITY-AI
desde el navegador. Su backend será el único cliente del servicio de seguridad
y no expondrá credenciales de servicio en JavaScript.

Variables previstas en el entorno de Plataforma Corporativa:

```text
PORTAL_SECURITY_MODE=disabled|shadow|enforced
PORTAL_SECURITY_BASE_URL=http://security-ai.example.internal
PORTAL_SECURITY_SERVICE_IDENTITY=<identidad-de-servicio>
PORTAL_SECURITY_TIMEOUT_SECONDS=3
```

Los secretos reales no se versionarán. `.env.example` solo contendrá nombres y
valores no sensibles.

### 5.1 Contexto del usuario

SECURITY-AI deberá responder un contexto equivalente a:

```json
{
  "usuario": {
    "id": "uuid-o-identificador-estable",
    "nombre": "Nombre",
    "correo": "usuario@plastiempaques.com.ec",
    "estado": "ACTIVO"
  },
  "roles": [
    {"codigo": "COMERCIAL", "nombre": "Comercial"}
  ],
  "grupos": [],
  "portal_principal": "PLATAFORMA_CORPORATIVA",
  "portales": [
    {
      "codigo": "COMERCIALIA",
      "nombre": "Comercial IA",
      "descripcion": "Control comercial",
      "icono": "id-controlado-por-plataforma",
      "destino": "/comercial/",
      "abre_en_nueva_pestana": true,
      "autorizado": true
    }
  ],
  "politica_version": "2026-12-22.1"
}
```

No se devolverán portales denegados dentro de `portales`. Los campos de estado
global de la plataforma procederán de fuentes identificadas y no de valores fijos
en el frontend.

### 5.2 Autorización de apertura

Antes de seguir un enlace interno:

```text
POST /api/security/authorize
{
  "portal_codigo": "COMERCIALIA",
  "recurso": "/comercial/",
  "accion": "abrir"
}
```

La respuesta será `allow` o `deny`, con una razón auditable. El `destino`
efectivo se obtendrá exclusivamente del catálogo autorizado de SECURITY-AI; el
navegador no podrá proponer una URL arbitraria.

### 5.3 Auditoría

Cada intención de acceso deberá registrar como mínimo:

```text
usuario
sesion
portal
recurso
accion
resultado
motivo
fecha_hora
ip_origen
user_agent
portal_origen
```

El registro se realizará antes de responder la redirección cuando el portal lo
requiera. Un fallo de auditoría para un acceso privilegiado deberá denegar el
acceso.

## 6. Flujo objetivo

```text
1. Usuario abre portal.plastiempaques.com.ec
2. Plataforma comprueba una cookie de sesión HttpOnly y Secure
3. Sin sesión:
      redirige al flujo de autenticación de Entra ID
      SECURITY-AI valida la respuesta y crea una sesión
4. Con sesión:
      Plataforma consulta el contexto autorizado
      Renderiza únicamente portales y acciones permitidos
5. Usuario pulsa un portal:
      Plataforma solicita autorización y auditoría
      SECURITY-AI valida política y devuelve el destino del catálogo
6. Navegación al destino:
      el gateway o el portal destino vuelve a validar la sesión
7. El cierre de sesión revoca el acceso en todos los puntos integrados
```

## 7. Integración visual inmediata

El equipo de diseño puede continuar en
`apps/portal-corporativo` usando el contexto definido, siempre que:

- Las tarjetas se generen desde los datos de sesión y permisos.
- No se fijen nombres de usuario, roles, KPIs ni alertas de demostración como
  información operativa.
- Cada tarjeta pueda representar un portal, una gestión o un acceso rápido con
  código estable.
- Los estados “visible”, “pendiente”, “bloqueado” o “sin permiso” sean estados
  explícitos de la interfaz y no permisos inferidos.
- Los enlaces muestren una vista provisional mientras el backend aún no esté
  conectado, sin habilitar rutas productivas.

Las pantallas de `accesos-menues` pueden conservar su diseño, pero a partir de
la integración administrarán y consultarán datos de SECURITY-AI. No mantendrán
una segunda base de autoridad para los mismos usuarios y permisos.

## 8. Controles obligatorios antes de producción

- Cookie de sesión `HttpOnly`, `Secure` y `SameSite=Lax` o más restrictiva.
- CSRF protegido en operaciones que cambien estado.
- Expiración de sesión y revocación efectiva.
- Contraseñas locales deshabilitadas en producción cuando Entra ID esté activo.
- Validación de sesión en todos los endpoints, incluidos los de lectura.
- Validación de rol administrativo en todas las operaciones de escritura.
- Lista blanca de esquemas, hostnames y rutas de destino.
- Bloqueo de `javascript:`, URLs de otros dominios y rutas no registradas.
- No aceptar identidad, rol ni permisos declarados por el navegador.
- Protección contra fijación de sesión y sesiones simultáneas no autorizadas.
- Registro de denegaciones, errores y accesos a portales críticos.
- Secretos solo en variables de servicio con permisos restringidos.
- TLS terminado en un proxy central; ningún backend publicado por puerto alto.
- Cabeceras de seguridad y remediación de los hallazgos del Ethical Hacking que
  afecten los portales.

## 9. Migración de la seguridad actual

Estado actual:

- `accesos-menues` contiene usuarios, roles, grupos, menús y sesiones locales.
- La sesión web usa cookies `HttpOnly` y `SameSite=Lax`; las escrituras exigen
  un token CSRF vinculado a la sesión.
- `/api/portal/contexto` filtra menús, permisos y portales con el resolvedor
  RBAC del usuario.
- Las consultas administrativas, la auditoría, las sesiones y las operaciones
  de escritura exigen sesión y permiso efectivo.
- El backend incorpora un cliente configurable de SECURITY-AI en modos
  `disabled`, `shadow` y `enforced`; la fase central sigue pendiente en el
  proyecto SECURITY-AI.

Plan de migración:

1. Marcar las tablas y endpoints locales como legado.
2. Exportar identidades y asignaciones únicamente después de validar el modelo.
3. Migrar el catálogo de portales, roles, grupos y permisos a SECURITY-AI.
4. Cambiar `accesos-menues` para operar mediante la API de SECURITY-AI.
5. Deshabilitar autenticación local en el modo `enforced`.
6. Conservar una ventana de reconciliación en modo `shadow` sin decisiones reales.
7. Retirar los endpoints locales de autenticación cuando no queden consumidores.

No se eliminarán datos durante las primeras fases.

## 10. Fases de ejecución

### Fase 0: congelar línea base

- Confirmar `PortalesInteractivos` como checkout Git activo.
- No continuar desarrollo en la copia sin Git llamada
  `PLATAFORMACORPORATIVA`.
- Identificar y documentar las personalizaciones visuales que están en proceso.
- Definir el catálogo inicial de portales, roles y usuarios de prueba.

### Fase 1: servicio de seguridad en SECURITY-AI

- Crear un módulo separado para identidad, sesión y autorización de portales.
- Implementar el contrato de contexto, autorización y auditoría.
- Crear pruebas negativas: usuario anónimo, permiso insuficiente, destino
  manipulado, sesión vencida y cookie ausente.
- Preparar la configuración de Entra ID.

### Fase 2: adaptador de Plataforma Corporativa

- Crear un cliente servidor-a-servidor.
- Reemplazar lecturas locales de seguridad por el contexto central.
- Renderizar el portal exclusivamente desde ese contrato.
- Mantener el modo `shadow` para comparar respuestas sin habilitar acciones.

### Fase 3: destinos reales

- Registrar en SECURITY-AI cada portal con código, nombre, URL, tipo de acceso y
  política.
- Integrar primero ComercialIA como piloto.
- Confirmar que el destino vuelve a validar sesión y permiso.
- Eliminar la publicación directa de puertos altos frente a los usuarios.

### Fase 4: publicación controlada

- Publicar el Portal Corporativo bajo un hostname dedicado.
- Mantener TLS de origen y política de acceso en Cloudflare.
- Activar sesiones y auditoría en modo `enforced`.
- Efectuar pruebas desde LAN, VPN e Internet.

## 11. Catálogo inicial por completar

La siguiente matriz es un contrato para que diseño y negocio la completen. No
representa todavía permisos concedidos:

| Código | Portal | Destino interno | Roles permitidos | Ámbito |
| --- | --- | --- | --- | --- |
| `PLATAFORMA_CORPORATIVA` | Plataforma Corporativa | entrada principal | por definir | interno |
| `COMERCIALIA` | Comercial IA | `127.0.0.1:8094` | por definir | por definir |
| `RESPALDOS` | Respaldos SYSPRO | por confirmar | Sistemas | interno |
| `COTIZADOR` | Cotizador | por confirmar | Comercial / Compras | por definir |
| `RRHH` | RRHH y Marcación | por confirmar | RRHH | interno |
| `DOCUMENTOS` | Monitor de Documentos | `127.0.0.1:8090` | por definir | interno |
| `FINANZAS` | BG y PyG | por confirmar | Finanzas | interno |

Cada fila requiere confirmación funcional antes de habilitarse.

## 12. Criterios de aceptación

- Un usuario sin sesión no puede acceder a datos de portales ni ejecutar
  acciones.
- El Portal Corporativo no contiene tarjetas productivas construidas con una
  lista fija.
- Un usuario recibe únicamente los portales autorizados por SECURITY-AI.
- Manipular el código o destino en el navegador no permite saltarse la
  autorización.
- Un enlace directo a un portal no autorizado devuelve denegación.
- Toda apertura y denegación queda auditada.
- Cerrar una sesión invalida los accesos dependientes.
- Ningún token de servicio, contraseña o clave aparece en el frontend, logs o
  repositorio.
- Las pruebas de autorización se ejecutan sin red y con identidades simuladas.
- La publicación solo se activa después de validar TLS, firewall, gateway y
  política en Cloudflare.

## 13. Decisiones aún pendientes

1. Confirmar Entra ID como único proveedor de autenticación productivo.
2. Definir usuarios, roles y grupos iniciales.
3. Completar el catálogo de portales y el hostname de cada destino.
4. Decidir qué portales serán públicos y cuáles permanecerán detrás de VPN.
5. Confirmar cómo se aplicará la validación en cada portal: gateway común,
  middleware del backend o ambos.
6. Definir el tratamiento de la base SQLite actual y el plazo de migración.

## 14. Primeras tareas ejecutables

### En Plataforma Corporativa

- [x] Mantener cambios visuales únicamente en `PortalesInteractivos`.
- [x] Incorporar del contrato una capa de cliente de seguridad.
- [x] Reemplazar el fallback de usuario y accesos estáticos por estados
      explícitos de carga, sin sesión y denegado.
- [x] Transformar las tarjetas en componentes alimentados por el contexto
      remoto.
- [x] Añadir pruebas de que el contexto y la autorización no exponen accesos
      no autorizados.

### En SECURITY-AI

- [ ] Crear el módulo independiente de seguridad para portales.
- [ ] Implementar el contrato de contexto y autorización.
- [ ] Implementar auditoría de navegación y denegador.
- [ ] Definir las políticas y el catálogo de pruebas.
- [ ] Preparar la integración con Entra ID.

El inicio de la fase 1 corresponde a SECURITY-AI. El diseño en este repositorio
puede continuar en paralelo usando el esquema JSON del apartado 5.1.
