PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_login TEXT,
  nombre TEXT NOT NULL,
  correo TEXT NOT NULL UNIQUE,
  password_hash TEXT,
  must_change_password INTEGER NOT NULL DEFAULT 0,
  cargo TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  avatar_url TEXT,
  fecha_creacion TEXT NOT NULL,
  ultimo_acceso TEXT
);

CREATE TABLE IF NOT EXISTS roles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  descripcion TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO'
);

CREATE TABLE IF NOT EXISTS grupos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  descripcion TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO'
);

CREATE TABLE IF NOT EXISTS usuarios_roles (
  usuario_id INTEGER NOT NULL,
  rol_id INTEGER NOT NULL,
  PRIMARY KEY (usuario_id, rol_id),
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (rol_id) REFERENCES roles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS usuarios_grupos (
  usuario_id INTEGER NOT NULL,
  grupo_id INTEGER NOT NULL,
  PRIMARY KEY (usuario_id, grupo_id),
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS portales (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  tipo TEXT NOT NULL,
  url_base TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO'
);

CREATE TABLE IF NOT EXISTS modulos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  portal_id INTEGER NOT NULL,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  descripcion TEXT,
  icono TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  FOREIGN KEY (portal_id) REFERENCES portales(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS menus (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  portal_id INTEGER,
  modulo_id INTEGER,
  menu_padre_id INTEGER,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  icono TEXT,
  orden INTEGER DEFAULT 0,
  url TEXT,
  componente TEXT,
  abre_nueva_pestana INTEGER DEFAULT 0,
  requiere_log INTEGER DEFAULT 1,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  FOREIGN KEY (portal_id) REFERENCES portales(id) ON DELETE SET NULL,
  FOREIGN KEY (modulo_id) REFERENCES modulos(id) ON DELETE SET NULL,
  FOREIGN KEY (menu_padre_id) REFERENCES menus(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS opciones_programa (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  menu_id INTEGER NOT NULL,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  tipo TEXT NOT NULL,
  url TEXT,
  componente TEXT,
  abre_nueva_pestana INTEGER DEFAULT 0,
  requiere_log INTEGER DEFAULT 1,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  FOREIGN KEY (menu_id) REFERENCES menus(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS permisos_rol (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  rol_id INTEGER NOT NULL,
  opcion_id INTEGER NOT NULL,
  permiso TEXT NOT NULL,
  UNIQUE (rol_id, opcion_id),
  FOREIGN KEY (rol_id) REFERENCES roles(id) ON DELETE CASCADE,
  FOREIGN KEY (opcion_id) REFERENCES opciones_programa(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS permisos_usuario (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER NOT NULL,
  opcion_id INTEGER NOT NULL,
  permiso TEXT NOT NULL,
  UNIQUE (usuario_id, opcion_id),
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (opcion_id) REFERENCES opciones_programa(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS permisos_grupo (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  grupo_id INTEGER NOT NULL,
  opcion_id INTEGER NOT NULL,
  permiso TEXT NOT NULL,
  UNIQUE (grupo_id, opcion_id),
  FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE,
  FOREIGN KEY (opcion_id) REFERENCES opciones_programa(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS log_accesos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER,
  rol_id INTEGER,
  portal_id INTEGER,
  modulo_id INTEGER,
  menu_id INTEGER,
  opcion_id INTEGER,
  programa_nombre TEXT,
  programa_url TEXT,
  fecha_acceso TEXT,
  hora_inicio TEXT,
  hora_fin TEXT,
  duracion_segundos INTEGER,
  estado TEXT,
  ip TEXT,
  equipo TEXT,
  navegador TEXT,
  mensaje_error TEXT
);

CREATE TABLE IF NOT EXISTS sesiones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token TEXT UNIQUE,
  csrf_token TEXT,
  usuario_id INTEGER NOT NULL,
  inicio TEXT NOT NULL,
  fin TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVA',
  ip TEXT,
  equipo TEXT,
  navegador TEXT,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS log_actividad (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER,
  fecha_hora TEXT NOT NULL,
  accion TEXT NOT NULL,
  detalle TEXT,
  ip TEXT,
  equipo TEXT
);

CREATE TABLE IF NOT EXISTS access_meta (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  version INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT NOT NULL
);

INSERT OR IGNORE INTO access_meta (id, version, updated_at)
VALUES (1, 1, datetime('now'));

CREATE TABLE IF NOT EXISTS portal_launch_tickets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_hash TEXT NOT NULL UNIQUE,
  sesion_id INTEGER NOT NULL,
  usuario_id INTEGER NOT NULL,
  portal_codigo TEXT NOT NULL,
  recurso TEXT,
  return_to TEXT NOT NULL DEFAULT '/portal-corporativo/',
  issued_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  consumed_at TEXT,
  FOREIGN KEY (sesion_id) REFERENCES sesiones(id) ON DELETE CASCADE,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS usuario_accesos_externos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER NOT NULL,
  sistema TEXT NOT NULL,
  usuario_externo TEXT,
  clave_cifrada TEXT,
  perfil TEXT,
  url_acceso TEXT,
  notas TEXT,
  ejecutable TEXT,
  wcf TEXT,
  basedir TEXT,
  compania TEXT,
  modo_completo INTEGER NOT NULL DEFAULT 1,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  actualizado_en TEXT NOT NULL,
  UNIQUE (usuario_id, sistema),
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS usuario_codigos_credencial (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER NOT NULL,
  codigo_hash TEXT NOT NULL,
  expira_en TEXT NOT NULL,
  usado_en TEXT,
  creado_en TEXT NOT NULL,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS external_launch_tickets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token_hash TEXT NOT NULL UNIQUE,
  usuario_id INTEGER NOT NULL,
  sistema TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  consumed_at TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS compras_proveedores (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT NOT NULL UNIQUE,
  nombre TEXT NOT NULL,
  ruc TEXT,
  estado TEXT NOT NULL DEFAULT 'ACTIVO',
  fecha_creacion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS compras_ordenes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  numero TEXT NOT NULL UNIQUE,
  proveedor_id INTEGER NOT NULL,
  solicitante_id INTEGER NOT NULL,
  fecha_emision TEXT NOT NULL,
  fecha_entrega TEXT,
  monto_total REAL NOT NULL,
  moneda TEXT NOT NULL DEFAULT 'USD',
  estado TEXT NOT NULL DEFAULT 'BORRADOR',
  FOREIGN KEY (proveedor_id) REFERENCES compras_proveedores(id),
  FOREIGN KEY (solicitante_id) REFERENCES usuarios(id)
);

CREATE INDEX IF NOT EXISTS idx_log_accesos_fecha_acceso ON log_accesos(fecha_acceso);
CREATE INDEX IF NOT EXISTS idx_log_actividad_fecha_hora ON log_actividad(fecha_hora);
CREATE INDEX IF NOT EXISTS idx_usuarios_roles_rol_id ON usuarios_roles(rol_id);
CREATE INDEX IF NOT EXISTS idx_usuarios_grupos_grupo_id ON usuarios_grupos(grupo_id);
CREATE INDEX IF NOT EXISTS idx_sesiones_usuario_id ON sesiones(usuario_id);
CREATE INDEX IF NOT EXISTS idx_sesiones_token ON sesiones(token);
CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_login
  ON usuarios(usuario_login)
  WHERE usuario_login IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_launch_tickets_expiry
  ON portal_launch_tickets(expires_at, consumed_at);
CREATE INDEX IF NOT EXISTS idx_external_access_user
  ON usuario_accesos_externos(usuario_id);
CREATE INDEX IF NOT EXISTS idx_credential_codes_user
  ON usuario_codigos_credencial(usuario_id, usado_en, expira_en);
CREATE INDEX IF NOT EXISTS idx_external_launch_expiry
  ON external_launch_tickets(expires_at, consumed_at);
CREATE INDEX IF NOT EXISTS idx_compras_ordenes_proveedor ON compras_ordenes(proveedor_id);
CREATE INDEX IF NOT EXISTS idx_compras_ordenes_estado ON compras_ordenes(estado);
