# Auditoría de línea gráfica de subportales

**Fecha:** 2026-12-25
**Referencia:** Inteligencia Comercial (`COMERCIALIA`)
**Alcance:** 12 claquetas funcionales y 11 fichas de iniciativas en desarrollo

## Tokens visuales de referencia

- Riel izquierdo: `148 px`, degradado `#032957 → #051d43`.
- Marca superior PESA y pie con «Cerrar portal» + Accesos Digitales.
- Navegación compacta con estado activo azul.
- Franja superior: degradado
  `rgba(34,118,169,.92) → rgba(8,39,73,.98) → #061930`, texto blanco.
- Encabezado integrado de 98 px con marca/estado, título, descripción, alcance,
  usuario/rol, ayuda y salida.

## Resultado

| Portal | Riel | Franja superior | Resultado |
| --- | ---: | ---: | --- |
| Inteligencia Comercial | 148 px | 98 px | Referencia |
| Cotizador con IA | 148 px | 98 px | Corregido |
| SysproElearning · Tutorials | 148 px | 88 px | Corregido |
| Respaldos y Restauraciones | 148 px | 88 px | Cumple |
| Asistente RRHH -IA | 148 px | 88 px | Cumple |
| Compras | 148 px | 88 px | Corregido |
| RRHH | 148 px | 88 px | Cumple |
| Finanzas | 148 px | 88 px | Cumple |
| Manufactura SYSPROMOM | 148 px | 88 px | Cumple |
| Marcación 7 Time | 148 px | 88 px | Cumple |
| Documentos Electrónicos | 148 px | 88 px | Cumple |
| Simulador de Costos | 148 px | 98 px | Cumple |

## Correcciones aplicadas

### SysproElearning · Tutorials

- Riel reducido de 178 px a 148 px.
- Marca PESA, estado, navegación y pie alineados con la plataforma.
- Franja superior blanca reemplazada por el degradado azul corporativo.
- Agregado «Cerrar portal» con retorno a `/portal-corporativo/`.
- Acciones de sesión reubicadas en la franja superior.

Respaldo remoto:
`/home/joseph/syspro-tutorials-20260513/backups/platform-line-20261225`

### Compras

- Franja superior fijada en 88 px de alto.
- Colores, riel, navegación y pie ya coincidían con la referencia.

Respaldo remoto:
`/home/plataformacorporativa/backups/compras/platform-line-20261225`

### Cotizador con IA

- Franja superior migrada al formato completo de Inteligencia Comercial.
- Panel, Usuarios, Ayuda y Jerarquía comparten el mismo componente visual.
- Agregados estado operativo, alcance, usuario/rol, avatar, ayuda F2 y Salida.
- «Cerrar portal» devuelve a `http://192.168.1.40:8010/portal-corporativo/`.

Respaldo remoto:
`/home/joseph/cotizador/backups/topbar-comercial-20261225`

### Fichas en desarrollo

- Las 11 iniciativas usan riel de 148 px, barra superior de 98 px y los mismos
  tokens visuales de Inteligencia Comercial.
- La cabecera muestra estado «En desarrollo», título, descripción, alcance de
  evaluación, responsable de portafolio y retorno al Portal Corporativo.

Respaldo remoto:
`/home/plataformacorporativa/backups/portal-corporativo/topbar-homogeneous-20261225`

## Verificación

- 23 de 23 experiencias verificadas: 12 portales operativos y 11 fichas en desarrollo.
- 12 de 12 claquetas abiertas mediante `/portal/abrir/{codigo}` con SSO.
- 11 de 11 fichas abiertas mediante `roadmap.html?proyecto=...`.
- 23 de 23 con riel de 148 px y los tokens visuales de la franja superior correctos.
- Sin errores HTTP, de consola o de JavaScript durante la auditoría.
- «Cerrar portal» de Tutorials devolvió correctamente al Portal Corporativo.
- Cotizador validado en Panel, Usuarios, Ayuda y Jerarquía, incluida la tecla F2.

Evidencia local:
`C:/Users/Public/Documents/portal-ui-audit/homogeneous-final.json`
