# Access Data Warehouse

La base operativa `portal-data/accesos_menues.sqlite` sigue siendo la fuente de
verdad para usuarios, roles, grupos, portales, menus, opciones y permisos.

`portal-data/access_dw.sqlite` es una capa derivada de lectura rapida:

- materializa el permiso efectivo por usuario y opcion;
- conserva codigo, nombre, URL, portal, modulo y origen del permiso;
- usa WAL y una clave primaria por `(usuario_id, option_codigo)`;
- se reconstruye mediante escritura atomica cuando cambia el modelo de acceso.

Los triggers de las tablas de identidad y permisos incrementan
`access_meta.version`. El backend compara esa version con la cache en memoria:

- si coincide, responde sin consultar tablas operativas;
- si cambio, reconstruye el DW y sustituye la cache;
- las comprobaciones de permiso y el contexto quedan en tiempo O(1) por usuario.

## Observabilidad

- `GET /api/dw/access/status`: version, filas materializadas, usuarios y tamano.
- `/api/portal/contexto` agrega `X-Access-Data-Source: access-dw-cache`.
- El mismo endpoint agrega `Server-Timing: access-context;dur=<ms>`.

El archivo DW es local al nodo. Si mas adelante se despliega `SysproDW` central,
esta capa puede publicarse en su esquema de seguridad sin cambiar el contrato de
los portales.
