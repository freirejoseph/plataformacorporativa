# Auditoría de línea gráfica de subportales

**Fecha:** 2026-12-25  
**Referencia:** Inteligencia Comercial (`COMERCIALIA`)  
**Alcance:** 12 claquetas funcionales publicadas en el Portal Corporativo

## Tokens visuales de referencia

- Riel izquierdo: `148 px`, degradado `#032957 → #051d43`.
- Marca superior PESA y pie con «Cerrar portal» + Accesos Digitales.
- Navegación compacta con estado activo azul.
- Franja superior: degradado
  `rgba(34,118,169,.92) → rgba(8,39,73,.98) → #061930`, texto blanco.
- Encabezado integrado de 88 px en módulos estándar y 98 px en las vistas
  de grilla de Inteligencia Comercial y Simulador de Costos.

## Resultado

| Portal | Riel | Franja superior | Resultado |
| --- | ---: | ---: | --- |
| Inteligencia Comercial | 148 px | 98 px | Referencia |
| Cotizador con IA | 148 px | 88 px | Cumple |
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

## Verificación

- 12 de 12 claquetas abiertas mediante `/portal/abrir/{codigo}` con SSO.
- 12 de 12 con riel de 148 px y el degradado izquierdo correcto.
- 12 de 12 con los tokens de color de la franja superior correctos.
- Sin errores HTTP, de consola o de JavaScript durante la auditoría.
- «Cerrar portal» de Tutorials devolvió correctamente al Portal Corporativo.

Evidencia local:
`C:/Users/Public/Documents/portal-ui-audit/rail-audit-final.json`
