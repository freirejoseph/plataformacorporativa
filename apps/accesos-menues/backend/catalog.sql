INSERT OR IGNORE INTO roles (codigo, nombre, descripcion, estado) VALUES
('SUPER_ADMIN', 'Super Administrador', 'Acceso total al sistema', 'ACTIVO'),
('ADMIN', 'Administrador', 'Administracion y configuracion', 'ACTIVO'),
('GERENTE', 'Gerente', 'Gestion general', 'ACTIVO'),
('CONTADOR', 'Contador', 'Finanzas y contabilidad', 'ACTIVO'),
('BASICO', 'Usuario Basico', 'Accesos limitados', 'ACTIVO'),
('INVITADO', 'Invitado', 'Solo lectura de reportes', 'ACTIVO');

INSERT OR IGNORE INTO grupos (codigo, nombre, descripcion, estado) VALUES
('GRP_ADMIN', 'Administracion', 'Usuarios administrativos', 'ACTIVO'),
('GRP_PLANTA', 'Planta', 'Usuarios de planta', 'ACTIVO'),
('GRP_FIN', 'Finanzas', 'Usuarios de finanzas', 'ACTIVO');

INSERT INTO portales (codigo, nombre, tipo, url_base, estado) VALUES
('ACCESOS', 'Accesos y Menues', 'PORTAL', '/apps/accesos-menues/frontend/index.html', 'ACTIVO'),
('COMPRAS', 'Compras', 'PORTAL', '/apps/compras/frontend/index.html', 'ACTIVO'),
('COMERCIALIA', 'Comercial IA', 'PORTAL', 'http://192.168.1.40:8094/', 'ACTIVO'),
('COTIZADOR', 'Cotizador con IA', 'PORTAL', 'http://192.168.1.40:8100/', 'ACTIVO'),
('RRHH_SIMULACION', 'RRHH Simulacion', 'PORTAL', 'http://192.168.1.40:8710/', 'ACTIVO'),
('RRHH_ASISTENTE_IA', 'Asistente RRHH -IA', 'PORTAL', 'http://192.168.1.40:8710/ia', 'ACTIVO'),
('MARCACION_7TIME', 'Marcacion 7 Time', 'PORTAL', 'http://192.168.1.40:8700/', 'ACTIVO'),
('BG_PYG', 'BG y PyG con IA', 'PORTAL', 'http://192.168.1.40:8093/', 'ACTIVO'),
('RESPALDOS_SYSPRO', 'Respaldos SYSPRO', 'PORTAL', 'http://192.168.1.40:8091/', 'ACTIVO'),
('ASISTENTE_RESPALDOS', 'Asistente IA Respaldos SYSPRO', 'PORTAL', 'http://192.168.1.40:8092/', 'ACTIVO'),
('TUTORIALS', 'SYSPRO Tutorials', 'PORTAL', 'http://192.168.1.40/TUTORIALS/', 'ACTIVO'),
('PORTAL_MONITOR', 'Portal Monitor', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/portal-monitor/', 'ACTIVO'),
('DOCUMENTOS_ELECTRONICOS', 'Monitor de Documentos Electronicos', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/documentos-electronicos/', 'ACTIVO'),
('SYSPROMOM', 'SYSPROMOM', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/SYSPROMOM/', 'ACTIVO'),
('SIMULADOR_COSTOS', 'Simulador de Costos', 'PORTAL', 'http://192.168.1.40:8095/', 'ACTIVO')
ON CONFLICT(codigo) DO UPDATE SET
  nombre = excluded.nombre,
  tipo = excluded.tipo,
  url_base = excluded.url_base,
  estado = excluded.estado;

UPDATE portales
SET estado = 'INACTIVO'
WHERE codigo IN ('SYSPRO', 'ODOO_RRHH', 'REPORTES');

INSERT INTO modulos (portal_id, codigo, nombre, descripcion, icono, estado) VALUES
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), 'ACCESOS_CORE', 'Accesos y Menues', 'Gobierno de usuarios, roles y permisos', 'lock', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COMPRAS'), 'COMPRAS_CORE', 'Compras', 'Proveedores y ordenes de compra', 'cart', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COMERCIALIA'), 'COMERCIALIA_CORE', 'Comercial IA', 'Analitica comercial', 'chart', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COTIZADOR'), 'COTIZADOR_CORE', 'Cotizador con IA', 'Cotizacion y estimacion', 'calculator', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RRHH_SIMULACION'), 'RRHH_SIMULACION_CORE', 'RRHH Simulacion', 'Simulacion y analisis de nomina', 'users', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RRHH_ASISTENTE_IA'), 'RRHH_ASISTENTE_IA_CORE', 'Asistente RRHH -IA', 'Asistente inteligente de RRHH', 'sparkles', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'MARCACION_7TIME'), 'MARCACION_CORE', 'Marcacion 7 Time', 'Asistencia y marcacion', 'clock', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'BG_PYG'), 'BG_PYG_CORE', 'BG y PyG con IA', 'Balance y resultados financieros', 'finance', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RESPALDOS_SYSPRO'), 'RESPALDOS_CORE', 'Respaldos SYSPRO', 'Respaldo y restauracion', 'backup', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ASISTENTE_RESPALDOS'), 'ASISTENTE_RESPALDOS_CORE', 'Asistente IA Respaldos SYSPRO', 'Asistente de respaldos', 'sparkles', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'TUTORIALS'), 'TUTORIALS_CORE', 'SYSPRO Tutorials', 'Guias y capacitacion', 'book', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'PORTAL_MONITOR'), 'PORTAL_MONITOR_CORE', 'Portal Monitor', 'Monitoreo de procesos', 'activity', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'DOCUMENTOS_ELECTRONICOS'), 'DOCUMENTOS_CORE', 'Documentos Electronicos', 'Monitoreo documental', 'file', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'SYSPROMOM'), 'SYSPROMOM_CORE', 'SYSPROMOM', 'Resumen de operacion industrial', 'factory', 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'SIMULADOR_COSTOS'), 'COSTOS_CORE', 'Simulador de Costos', 'Cost Driver REAL y simulacion de costos industriales', 'calculator', 'ACTIVO')
ON CONFLICT(codigo) DO UPDATE SET
  portal_id = excluded.portal_id,
  nombre = excluded.nombre,
  descripcion = excluded.descripcion,
  estado = excluded.estado;

INSERT INTO menus (
  portal_id, modulo_id, menu_padre_id, codigo, nombre, icono, orden,
  url, componente, abre_nueva_pestana, requiere_log, estado
) VALUES
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_DASH', 'Dashboard', 'dashboard', 1, '/apps/accesos-menues/frontend/index.html', 'dashboard', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_USUARIOS', 'Usuarios y Accesos', 'users', 2, '/apps/accesos-menues/frontend/index.html#usuarios', 'usuarios', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_ROLES', 'Roles y Permisos', 'shield', 3, '/apps/accesos-menues/frontend/index.html#roles', 'roles', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_GRUPOS', 'Grupos', 'group', 4, '/apps/accesos-menues/frontend/index.html#grupos', 'grupos', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_PORTALES', 'Portales y Modulos', 'portal', 5, '/apps/accesos-menues/frontend/index.html#portales', 'portales', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ACCESOS'), (SELECT id FROM modulos WHERE codigo = 'ACCESOS_CORE'), NULL, 'MENU_AUDIT', 'Auditoria', 'audit', 6, '/apps/accesos-menues/frontend/index.html#auditoria', 'auditoria', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COMPRAS'), (SELECT id FROM modulos WHERE codigo = 'COMPRAS_CORE'), NULL, 'MENU_COMPRAS', 'Tablero de Compras', 'cart', 1, '/apps/compras/frontend/index.html', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COMERCIALIA'), (SELECT id FROM modulos WHERE codigo = 'COMERCIALIA_CORE'), NULL, 'MENU_COMERCIALIA', 'Comercial IA', 'chart', 1, 'http://192.168.1.40:8094/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'COTIZADOR'), (SELECT id FROM modulos WHERE codigo = 'COTIZADOR_CORE'), NULL, 'MENU_COTIZADOR', 'Cotizador con IA', 'calculator', 1, 'http://192.168.1.40:8100/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RRHH_SIMULACION'), (SELECT id FROM modulos WHERE codigo = 'RRHH_SIMULACION_CORE'), NULL, 'MENU_RRHH_SIMULACION', 'RRHH Simulacion', 'users', 1, 'http://192.168.1.40:8710/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RRHH_ASISTENTE_IA'), (SELECT id FROM modulos WHERE codigo = 'RRHH_ASISTENTE_IA_CORE'), NULL, 'MENU_RRHH_ASISTENTE_IA', 'Asistente RRHH -IA', 'sparkles', 1, 'http://192.168.1.40:8710/ia', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'MARCACION_7TIME'), (SELECT id FROM modulos WHERE codigo = 'MARCACION_CORE'), NULL, 'MENU_MARCACION_7TIME', 'Marcacion 7 Time', 'clock', 1, 'http://192.168.1.40:8700/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'BG_PYG'), (SELECT id FROM modulos WHERE codigo = 'BG_PYG_CORE'), NULL, 'MENU_BG_PYG', 'BG y PyG con IA', 'finance', 1, 'http://192.168.1.40:8093/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'RESPALDOS_SYSPRO'), (SELECT id FROM modulos WHERE codigo = 'RESPALDOS_CORE'), NULL, 'MENU_RESPALDOS_SYSPRO', 'Respaldos SYSPRO', 'backup', 1, 'http://192.168.1.40:8091/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'ASISTENTE_RESPALDOS'), (SELECT id FROM modulos WHERE codigo = 'ASISTENTE_RESPALDOS_CORE'), NULL, 'MENU_ASISTENTE_RESPALDOS', 'Asistente IA Respaldos SYSPRO', 'sparkles', 1, 'http://192.168.1.40:8092/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'TUTORIALS'), (SELECT id FROM modulos WHERE codigo = 'TUTORIALS_CORE'), NULL, 'MENU_TUTORIALS', 'SYSPRO Tutorials', 'book', 1, 'http://192.168.1.40/TUTORIALS/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'PORTAL_MONITOR'), (SELECT id FROM modulos WHERE codigo = 'PORTAL_MONITOR_CORE'), NULL, 'MENU_PORTAL_MONITOR', 'Portal Monitor', 'activity', 1, 'http://192.168.1.40/DESARROLLOS/portal-monitor/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'DOCUMENTOS_ELECTRONICOS'), (SELECT id FROM modulos WHERE codigo = 'DOCUMENTOS_CORE'), NULL, 'MENU_DOCUMENTOS_ELECTRONICOS', 'Documentos Electronicos', 'file', 1, 'http://192.168.1.40/DESARROLLOS/documentos-electronicos/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'SYSPROMOM'), (SELECT id FROM modulos WHERE codigo = 'SYSPROMOM_CORE'), NULL, 'MENU_SYSPROMOM', 'SYSPROMOM', 'factory', 1, 'http://192.168.1.40/DESARROLLOS/SYSPROMOM/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM portales WHERE codigo = 'SIMULADOR_COSTOS'), (SELECT id FROM modulos WHERE codigo = 'COSTOS_CORE'), NULL, 'MENU_SIMULADOR_COSTOS', 'Simulador de Costos', 'calculator', 1, 'http://192.168.1.40:8095/', 'clock', 0, 1, 'ACTIVO')
ON CONFLICT(codigo) DO UPDATE SET
  portal_id = excluded.portal_id,
  modulo_id = excluded.modulo_id,
  nombre = excluded.nombre,
  url = excluded.url,
  estado = excluded.estado;

INSERT INTO opciones_programa (
  menu_id, codigo, nombre, tipo, url, componente,
  abre_nueva_pestana, requiere_log, estado
) VALUES
((SELECT id FROM menus WHERE codigo = 'MENU_DASH'), 'OP_DASH', 'Ver Dashboard', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html', 'dashboard', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_USUARIOS'), 'OP_USERS', 'Gestion de Usuarios', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html#usuarios', 'usuarios', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_ROLES'), 'OP_ROLES', 'Gestion de Roles', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html#roles', 'roles', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_GRUPOS'), 'OP_GROUPS', 'Gestion de Grupos', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html#grupos', 'grupos', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_PORTALES'), 'OP_PORTALS', 'Gestion de Portales', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html#portales', 'portales', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_AUDIT'), 'OP_AUDIT', 'Ver Auditoria', 'COMPONENTE', '/apps/accesos-menues/frontend/index.html#auditoria', 'auditoria', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_COMPRAS'), 'OP_COMPRAS_VER', 'Consultar compras', 'COMPONENTE', '/apps/compras/frontend/index.html', 'compras-dashboard', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_COMPRAS'), 'OP_COMPRAS_GESTION', 'Gestionar compras', 'COMPONENTE', '/apps/compras/frontend/index.html', 'compras-gestion', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_COMERCIALIA'), 'OP_COMERCIALIA', 'Abrir Comercial IA', 'PORTAL', 'http://192.168.1.40:8094/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_COTIZADOR'), 'OP_COTIZADOR', 'Abrir Cotizador', 'PORTAL', 'http://192.168.1.40:8100/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_RRHH_SIMULACION'), 'OP_RRHH_SIMULACION', 'Abrir RRHH Simulacion', 'PORTAL', 'http://192.168.1.40:8710/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_RRHH_ASISTENTE_IA'), 'OP_RRHH_ASISTENTE_IA', 'Abrir Asistente RRHH -IA', 'PORTAL', 'http://192.168.1.40:8710/ia', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_MARCACION_7TIME'), 'OP_MARCACION_7TIME', 'Abrir Marcacion 7 Time', 'PORTAL', 'http://192.168.1.40:8700/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_BG_PYG'), 'OP_BG_PYG', 'Abrir BG y PyG', 'PORTAL', 'http://192.168.1.40:8093/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_RESPALDOS_SYSPRO'), 'OP_RESPALDOS_SYSPRO', 'Abrir Respaldos SYSPRO', 'PORTAL', 'http://192.168.1.40:8091/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_ASISTENTE_RESPALDOS'), 'OP_ASISTENTE_RESPALDOS', 'Abrir Asistente IA Respaldos', 'PORTAL', 'http://192.168.1.40:8092/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_TUTORIALS'), 'OP_TUTORIALS', 'Abrir SYSPRO Tutorials', 'PORTAL', 'http://192.168.1.40/TUTORIALS/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_PORTAL_MONITOR'), 'OP_PORTAL_MONITOR', 'Abrir Portal Monitor', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/portal-monitor/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_DOCUMENTOS_ELECTRONICOS'), 'OP_DOCUMENTOS_ELECTRONICOS', 'Abrir Documentos Electronicos', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/documentos-electronicos/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_SYSPROMOM'), 'OP_SYSPROMOM', 'Abrir SYSPROMOM', 'PORTAL', 'http://192.168.1.40/DESARROLLOS/SYSPROMOM/', 'clock', 0, 1, 'ACTIVO'),
((SELECT id FROM menus WHERE codigo = 'MENU_SIMULADOR_COSTOS'), 'OP_SIMULADOR_COSTOS', 'Abrir Simulador de Costos', 'PORTAL', 'http://192.168.1.40:8095/', 'clock', 0, 1, 'ACTIVO')
ON CONFLICT(codigo) DO UPDATE SET
  menu_id = excluded.menu_id,
  nombre = excluded.nombre,
  url = excluded.url,
  estado = excluded.estado;

INSERT OR IGNORE INTO permisos_rol (rol_id, opcion_id, permiso)
SELECT r.id, o.id, 'PERMITIDO'
FROM roles r, opciones_programa o
WHERE r.codigo IN ('SUPER_ADMIN', 'ADMIN');
