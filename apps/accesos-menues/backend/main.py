from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import subprocess
import sys
from collections.abc import Iterable
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock
from time import perf_counter
from typing import Any, Literal, Optional
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, FastAPI, HTTPException, Request, Response, Security
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.security import APIKeyCookie, APIKeyHeader
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth.security import (  # noqa: E402
    generate_token,
    hash_password,
    verify_password,
)
from shared.config.settings import load_settings  # noqa: E402
from shared.database.connection import get_sqlite_connection  # noqa: E402
from shared.menu_router.router import MenuItem, build_menu_tree  # noqa: E402
from shared.mail import send_email  # noqa: E402
from shared.permissions.resolver import (
    ALLOWED,
    DENIED,
    READ_ONLY,
    resolve_permissions,
)  # noqa: E402
from shared.security import (  # noqa: E402
    SecurityAIClient,
    SecurityAIUnavailable,
)

APP_DIR = Path(__file__).resolve().parent
PORTAL_DIR = APP_DIR.parent
FRONTEND_DIR = PORTAL_DIR / "frontend"
ASSETS_DIR = PORTAL_DIR / "assets"
CORPORATE_DIR = ROOT_DIR / "apps" / "portal-corporativo"
COMPRAS_FRONTEND_DIR = ROOT_DIR / "apps" / "compras" / "frontend"
PLATFORM_UI_DIR = ROOT_DIR / "apps" / "platform-ui"
SCHEMA_PATH = APP_DIR / "schema.sql"
CATALOG_PATH = APP_DIR / "catalog.sql"
SEED_PATH = APP_DIR / "seed.sql"
SETTINGS = load_settings(ROOT_DIR)
DB_PATH = Path(SETTINGS.database_path)
if not DB_PATH.is_absolute():
    DB_PATH = ROOT_DIR / DB_PATH
ACCESS_DW_PATH = Path(SETTINGS.access_dw_path)
if not ACCESS_DW_PATH.is_absolute():
    ACCESS_DW_PATH = ROOT_DIR / ACCESS_DW_PATH

SECURITY_AI = SecurityAIClient(SETTINGS)

SESSION_COOKIE = "plataforma_session"
CSRF_COOKIE = "plataforma_csrf"
CSRF_HEADER = "X-CSRF-Token"
MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
LOGIN_FAILURE_WINDOW = timedelta(minutes=15)
LOGIN_MAX_FAILURES = 5
LAUNCH_TICKET_TTL_SECONDS = 60
PORTAL_SSO_TOKEN_TTL_SECONDS = 45
LOGIN_FAILURES: dict[str, tuple[int, datetime]] = {}
LOGIN_FAILURES_LOCK = Lock()
ACCESS_CACHE_LOCK = Lock()
CREDENTIALS_KEY_LOCK = Lock()
ACCESS_CACHE_VERSION = -1
ACCESS_CACHE_USERS: dict[int, list[dict[str, Any]]] = {}
ACCESS_CACHE_USER_META: dict[int, dict[str, Any]] = {}
ACCESS_CACHE_MENUS: list[dict[str, Any]] = []
ACCESS_CACHE_BUILT_AT = ""
EXTERNAL_PORTAL_DEFAULTS = {
    "SYSPRO": {
        "nombre": "SYSPRO ERP",
        "url": SETTINGS.syspro_portal_url,
        "ejecutable": r"C:\SYSPRO61\BASE\IMPCSC.EXE",
        "wcf": "192.168.1.4:1978",
        "basedir": "0",
        "compania": "1",
        "modo_completo": True,
    },
    "ODOO8": {
        "nombre": "Odoo 8",
        "url": SETTINGS.odoo8_url,
        "ejecutable": "",
        "wcf": "",
        "basedir": "",
        "compania": "",
        "modo_completo": False,
    },
    "ODOO19": {
        "nombre": "Odoo 19",
        "url": (
            SETTINGS.odoo19_url
            if "/web/login" in SETTINGS.odoo19_url
            else f"{SETTINGS.odoo19_url.rstrip('/')}/web/login?db=ODOOPESA&redirect=%2Fodoo%3F"
        ),
        "ejecutable": "",
        "wcf": "",
        "basedir": "",
        "compania": "",
        "modo_completo": False,
    },
}
PORTAL_DISPLAY_LABELS = {
    "ACCESOS": "Administracion",
    "COMERCIALIA": "Inteligencia Comercial",
    "COMPRAS": "Compras",
    "RRHH_SIMULACION": "RRHH",
    "RRHH_ASISTENTE_IA": "Asistente RRHH -IA",
    "BG_PYG": "Finanzas",
    "SYSPROMOM": "Manufactura",
    "COTIZADOR": "Cotizador IA",
    "MARCACION_7TIME": "Marcación 7 Time",
    "RESPALDOS_SYSPRO": "Respaldos SYSPRO",
    "ASISTENTE_RESPALDOS": "Asistente Respaldos",
    "TUTORIALS": "Tutoriales SYSPRO",
    "PORTAL_MONITOR": "Portal Monitor",
    "DOCUMENTOS_ELECTRONICOS": "Documentos Electrónicos",
    "SIMULADOR_COSTOS": "Simulador de Costos",
}
PORTAL_DISPLAY_ORDER = [
    "COMERCIALIA",
    "COTIZADOR",
    "COMPRAS",
    "RRHH_SIMULACION",
    "RRHH_ASISTENTE_IA",
    "BG_PYG",
    "SYSPROMOM",
    "MARCACION_7TIME",
    "TUTORIALS",
    "RESPALDOS_SYSPRO",
    "DOCUMENTOS_ELECTRONICOS",
    "SIMULADOR_COSTOS",
    "ACCESOS",
]
USER_MODULE_CODES = set(PORTAL_DISPLAY_ORDER)
MODULE_OPTION_DEFAULT_GRANTS = {
    "ACCESOS": [
        "OP_DASH",
        "OP_USERS",
        "OP_ROLES",
        "OP_GROUPS",
        "OP_PORTALS",
        "OP_AUDIT",
    ],
    "COMPRAS": ["OP_COMPRAS_VER"],
}
SESSION_COOKIE_SECURITY = APIKeyCookie(name=SESSION_COOKIE, auto_error=False)
SESSION_HEADER_SECURITY = APIKeyHeader(
    name="X-Session-Token",
    auto_error=False,
    scheme_name="SessionHeaderLegacy",
)


def table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {str(row["name"]) for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def ensure_column(
    conn: sqlite3.Connection,
    table: str,
    column: str,
    definition: str,
) -> None:
    if column not in table_columns(conn, table):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def is_allowed_email_domain(email: str) -> bool:
    allowed = {
        domain.strip().lower()
        for domain in SETTINGS.allowed_email_domains.split(",")
        if domain.strip()
    }
    if not allowed:
        return True
    normalized = email.strip().lower()
    if "@" not in normalized:
        return False
    return normalized.rsplit("@", 1)[1] in allowed


def provision_master_admin(conn: sqlite3.Connection) -> None:
    username = SETTINGS.master_user.strip().lower()
    email = SETTINGS.master_admin_email.strip().lower()
    password = SETTINGS.master_password or SETTINGS.master_admin_password
    if not username and not email and not password:
        return
    if not password or (not username and not email):
        raise RuntimeError("Configura master_user/master_password o el correo de administrador.")
    if len(password) < 8:
        raise RuntimeError("La contrasena master debe tener al menos 8 caracteres.")
    if username and (
        len(username) < 3 or not all(char.isalnum() or char in "._-" for char in username)
    ):
        raise RuntimeError(
            "master_user debe tener al menos 3 caracteres alfanumericos, punto, guion o guion bajo."
        )
    if email and ("@" not in email or "." not in email):
        raise RuntimeError("MASTER_ADMIN_EMAIL no es un correo valido.")
    if email and not is_allowed_email_domain(email):
        raise RuntimeError("MASTER_ADMIN_EMAIL no pertenece a AUTH_ALLOWED_EMAIL_DOMAINS.")

    now = now_iso()
    role_row = conn.execute("SELECT id FROM roles WHERE codigo = 'SUPER_ADMIN' LIMIT 1").fetchone()
    if role_row:
        role_id = int(role_row["id"])
        conn.execute(
            "UPDATE roles SET estado = 'ACTIVO' WHERE id = ?",
            (role_id,),
        )
    else:
        cursor = conn.execute("""
            INSERT INTO roles (codigo, nombre, descripcion, estado)
            VALUES ('SUPER_ADMIN', 'Super Administrador', 'Acceso total al sistema', 'ACTIVO')
            """)
        role_id = int(cursor.lastrowid)

    user_row = None
    if username:
        user_row = conn.execute(
            "SELECT id, correo FROM usuarios WHERE lower(usuario_login) = lower(?) LIMIT 1",
            (username,),
        ).fetchone()
    if user_row is None and email:
        user_row = conn.execute(
            "SELECT id, correo FROM usuarios WHERE lower(correo) = lower(?) LIMIT 1",
            (email,),
        ).fetchone()
    password_hash = hash_password(password)
    if user_row:
        user_id = int(user_row["id"])
        conn.execute(
            """
            UPDATE usuarios
            SET usuario_login = ?, nombre = ?, cargo = 'Administrador Master',
                password_hash = ?, estado = 'ACTIVO'
            WHERE id = ?
            """,
            (
                username or None,
                SETTINGS.master_admin_name,
                password_hash,
                user_id,
            ),
        )
    else:
        account_email = email or f"{username}@master.local"
        cursor = conn.execute(
            """
            INSERT INTO usuarios (
              usuario_login, nombre, correo, password_hash, cargo, estado, avatar_url,
              fecha_creacion, ultimo_acceso
            )
            VALUES (?, ?, ?, ?, 'Administrador Master', 'ACTIVO', NULL, ?, NULL)
            """,
            (
                username or None,
                SETTINGS.master_admin_name,
                account_email,
                password_hash,
                now,
            ),
        )
        user_id = int(cursor.lastrowid)

    conn.execute(
        "INSERT OR IGNORE INTO usuarios_roles (usuario_id, rol_id) VALUES (?, ?)",
        (user_id, role_id),
    )
    conn.execute(
        """
        INSERT INTO permisos_rol (rol_id, opcion_id, permiso)
        SELECT ?, id, 'PERMITIDO' FROM opciones_programa WHERE true
        ON CONFLICT(rol_id, opcion_id) DO UPDATE SET permiso = 'PERMITIDO'
        """,
        (role_id,),
    )


ACCESS_TRIGGER_UPDATE_COLUMNS = {
    "usuarios": "nombre, correo, estado",
    "roles": "codigo, nombre, estado",
    "grupos": "codigo, nombre, estado",
    "usuarios_roles": "",
    "usuarios_grupos": "",
    "portales": "codigo, nombre, tipo, url_base, estado",
    "modulos": "portal_id, codigo, nombre, estado",
    "menus": ("portal_id, modulo_id, menu_padre_id, codigo, nombre, " "icono, orden, estado"),
    "opciones_programa": ("menu_id, codigo, nombre, tipo, url, componente, estado"),
    "permisos_rol": "permiso",
    "permisos_usuario": "permiso",
    "permisos_grupo": "permiso",
}


def ensure_access_triggers(conn: sqlite3.Connection) -> None:
    conn.execute("""
        INSERT OR IGNORE INTO access_meta (id, version, updated_at)
        VALUES (1, 1, strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        """)
    for table, update_columns in ACCESS_TRIGGER_UPDATE_COLUMNS.items():
        for operation in ("INSERT", "UPDATE", "DELETE"):
            if operation == "UPDATE" and not update_columns:
                continue
            trigger = f"trg_access_{table}_{operation.lower()}"
            conn.execute(f"DROP TRIGGER IF EXISTS {trigger}")
            event = f"UPDATE OF {update_columns}" if operation == "UPDATE" else operation
            conn.execute(f"""
                CREATE TRIGGER IF NOT EXISTS {trigger}
                AFTER {event} ON {table}
                BEGIN
                  UPDATE access_meta
                  SET version = version + 1,
                      updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                  WHERE id = 1;
                END
                """)


def bootstrap_database() -> None:
    if not SCHEMA_PATH.exists():
        return
    with database_connection() as conn:
        existing_tables = {
            str(row["name"])
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        if "usuarios" in existing_tables and "usuario_login" not in table_columns(conn, "usuarios"):
            conn.execute("ALTER TABLE usuarios ADD COLUMN usuario_login TEXT")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        ensure_column(conn, "usuarios", "usuario_login", "TEXT")
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_login
            ON usuarios(usuario_login)
            WHERE usuario_login IS NOT NULL
            """)
        ensure_column(conn, "usuarios", "password_hash", "TEXT")
        ensure_column(
            conn,
            "usuarios",
            "must_change_password",
            "INTEGER NOT NULL DEFAULT 0",
        )
        if "usuario_accesos_externos" in existing_tables:
            ensure_column(conn, "usuario_accesos_externos", "ejecutable", "TEXT")
            ensure_column(conn, "usuario_accesos_externos", "wcf", "TEXT")
            ensure_column(conn, "usuario_accesos_externos", "basedir", "TEXT")
            ensure_column(conn, "usuario_accesos_externos", "compania", "TEXT")
            ensure_column(
                conn,
                "usuario_accesos_externos",
                "modo_completo",
                "INTEGER NOT NULL DEFAULT 1",
            )
        ensure_column(conn, "sesiones", "token", "TEXT")
        ensure_column(conn, "sesiones", "csrf_token", "TEXT")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sesiones_token ON sesiones(token)")
        ensure_column(conn, "menus", "url", "TEXT")
        ensure_column(conn, "menus", "componente", "TEXT")
        ensure_column(conn, "menus", "abre_nueva_pestana", "INTEGER DEFAULT 0")
        ensure_column(conn, "menus", "requiere_log", "INTEGER DEFAULT 1")
        if SETTINGS.seed_demo_data and SEED_PATH.exists():
            conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
            conn.execute("""
                UPDATE permisos_rol
                SET permiso = 'DENEGADO'
                WHERE rol_id = (SELECT id FROM roles WHERE codigo = 'BASICO')
                  AND opcion_id IN (
                    SELECT id
                    FROM opciones_programa
                    WHERE codigo IN (
                      'OP_USERS', 'OP_ROLES', 'OP_GROUPS', 'OP_PORTALS', 'OP_AUDIT'
                    )
                  )
                """)
        if CATALOG_PATH.exists():
            conn.executescript(CATALOG_PATH.read_text(encoding="utf-8"))
        ensure_access_triggers(conn)
        provision_master_admin(conn)
        conn.commit()
    refresh_access_dw(force=True)


app = FastAPI(
    title="Accesos Menues",
    version="0.3.0",
    description="Tablero madre de usuarios, roles, grupos, menus, permisos y auditoria.",
)

allowed_origins = [origin.strip() for origin in SETTINGS.cors_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials="*" not in allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    code_by_status = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "TOO_MANY_REQUESTS",
        503: "SERVICE_UNAVAILABLE",
    }
    message = exc.detail if isinstance(exc.detail, str) else "Solicitud invalida."
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "ok": False,
            "error": {
                "code": code_by_status.get(exc.status_code, "HTTP_ERROR"),
                "message": message,
            },
        },
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "ok": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Los datos enviados no son validos.",
                "details": [
                    {
                        "field": ".".join(str(part) for part in item["loc"]),
                        "message": item["msg"],
                    }
                    for item in exc.errors()
                ],
            },
        },
    )


@app.middleware("http")
async def add_security_headers(request, call_next):  # type: ignore[no-untyped-def]
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=()",
    )
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'self';",
    )
    if (
        request.url.path.startswith("/api/")
        or request.url.path.endswith("/")
        or request.url.path.endswith((".html", ".js", ".css"))
    ):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def now_date() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def now_time() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).time().isoformat(timespec="seconds")


def parse_time_reference(value: str | None, fallback_date: str | None = None) -> datetime:
    reference_date = fallback_date or now_date()
    candidate = (value or "").strip()
    if not candidate:
        return datetime.now(timezone.utc).replace(microsecond=0)
    normalized = candidate.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
        if parsed.tzinfo is None:
            return parsed
        return parsed.astimezone(timezone.utc).replace(tzinfo=None)
    except ValueError:
        pass
    for pattern in ("%Y-%m-%d %H:%M:%S", "%H:%M:%S"):
        try:
            if pattern == "%H:%M:%S":
                combined = f"{reference_date} {candidate}"
                return datetime.strptime(combined, "%Y-%m-%d %H:%M:%S")
            return datetime.strptime(candidate, pattern)
        except ValueError:
            continue
    return datetime.now(timezone.utc).replace(microsecond=0)


def session_ttl() -> timedelta:
    hours = max(int(getattr(SETTINGS, "session_ttl_hours", 8)), 1)
    return timedelta(hours=hours)


def session_expires_at(session_row: dict[str, Any]) -> datetime:
    started = parse_time_reference(str(session_row.get("inicio") or now_iso()))
    return started + session_ttl()


def is_session_expired(session_row: dict[str, Any]) -> bool:
    estado = normalize_estado(session_row.get("estado"), "ACTIVA")
    if estado != "ACTIVA":
        return True
    return datetime.now(timezone.utc).replace(tzinfo=None) >= session_expires_at(session_row)


def expire_session(token: str, session_row: dict[str, Any]) -> None:
    if not token:
        return
    execute(
        """
        UPDATE sesiones
        SET fin = ?, estado = 'EXPIRADA'
        WHERE token = ? AND estado = 'ACTIVA'
        """,
        (now_iso(), token),
    )


def open_db() -> sqlite3.Connection:
    return get_sqlite_connection(DB_PATH)


@contextmanager
def database_connection():
    conn = open_db()
    try:
        yield conn
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with database_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def fetch_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with database_connection() as conn:
        row = conn.execute(sql, params).fetchone()
    return dict(row) if row else None


def execute(sql: str, params: tuple[Any, ...] = ()) -> int:
    with database_connection() as conn:
        cursor = conn.execute(sql, params)
        conn.commit()
        return int(cursor.lastrowid or 0)


def execute_many(statements: Iterable[tuple[str, tuple[Any, ...]]]) -> None:
    with database_connection() as conn:
        for sql, params in statements:
            conn.execute(sql, params)
        conn.commit()


def get_session_by_token(token: str) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT s.id, s.token, s.csrf_token, s.usuario_id, s.inicio, s.fin, s.estado,
               s.ip, s.equipo, s.navegador,
               COALESCE(u.nombre, 'Sistema') AS usuario_nombre,
               COALESCE(u.correo, '') AS usuario_correo,
               COALESCE(u.estado, 'INACTIVO') AS usuario_estado,
               COALESCE(u.must_change_password, 0) AS must_change_password
        FROM sesiones s
        LEFT JOIN usuarios u ON u.id = s.usuario_id
        WHERE s.token = ?
        LIMIT 1
        """,
        (token,),
    )


class LoginPayload(BaseModel):
    usuario: Optional[str] = Field(default=None, min_length=2, max_length=120)
    correo: Optional[str] = Field(default=None, min_length=5, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class UsuarioCreate(BaseModel):
    usuario_login: Optional[str] = Field(default=None, min_length=3, max_length=60)
    nombre: str = Field(min_length=2, max_length=120)
    correo: str = Field(min_length=5, max_length=120)
    cargo: Optional[str] = Field(default=None, max_length=120)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)
    password_plain: Optional[str] = Field(default=None, min_length=8, max_length=256)
    must_change_password: bool = False
    modulos_permitidos: Optional[list[str]] = None


class UsuarioUpdate(BaseModel):
    usuario_login: Optional[str] = Field(default=None, min_length=3, max_length=60)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    correo: Optional[str] = Field(default=None, min_length=5, max_length=120)
    cargo: Optional[str] = Field(default=None, max_length=120)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)
    password_plain: Optional[str] = Field(default=None, min_length=8, max_length=256)
    must_change_password: Optional[bool] = None
    modulos_permitidos: Optional[list[str]] = None


class ChangePasswordPayload(BaseModel):
    password_actual: Optional[str] = Field(default=None, max_length=256)
    password_nueva: str = Field(min_length=8, max_length=256)


class CredentialCodeRedeemPayload(BaseModel):
    correo: str = Field(min_length=5, max_length=120)
    codigo: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")
    password_nueva: str = Field(min_length=8, max_length=256)


class RolePayload(BaseModel):
    codigo: str = Field(min_length=2, max_length=50)
    nombre: str = Field(min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class RoleUpdatePayload(BaseModel):
    codigo: Optional[str] = Field(default=None, min_length=2, max_length=50)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)


class GroupPayload(BaseModel):
    codigo: str = Field(min_length=2, max_length=50)
    nombre: str = Field(min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class GroupUpdatePayload(BaseModel):
    codigo: Optional[str] = Field(default=None, min_length=2, max_length=50)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)


class AssignmentPayload(BaseModel):
    rol_id: Optional[int] = Field(default=None, ge=1)
    grupo_id: Optional[int] = Field(default=None, ge=1)


class PortalPayload(BaseModel):
    codigo: str = Field(min_length=2, max_length=64)
    nombre: str = Field(min_length=2, max_length=120)
    tipo: str = Field(default="PORTAL", min_length=2, max_length=40)
    url_base: Optional[str] = Field(default=None, max_length=255)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class PortalUpdatePayload(BaseModel):
    codigo: Optional[str] = Field(default=None, min_length=2, max_length=64)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    tipo: Optional[str] = Field(default=None, min_length=2, max_length=40)
    url_base: Optional[str] = Field(default=None, max_length=255)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)


class PermissionAssignmentPayload(BaseModel):
    permiso: Literal[
        "PERMITIDO",
        "SOLO_LECTURA",
        "DENEGADO",
    ]


class PortalAuthorizationPayload(BaseModel):
    portal_codigo: str = Field(min_length=2, max_length=64)
    recurso: Optional[str] = Field(default=None, max_length=255)
    accion: str = Field(default="abrir", min_length=2, max_length=40)


class LaunchTicketPayload(BaseModel):
    ticket: str = Field(min_length=20, max_length=256)


class ExternalAccessPayload(BaseModel):
    usuario_externo: Optional[str] = Field(default=None, max_length=120)
    clave_externa: Optional[str] = Field(default=None, max_length=256)
    perfil: Optional[str] = Field(default=None, max_length=120)
    url_acceso: Optional[str] = Field(default=None, max_length=255)
    notas: Optional[str] = Field(default=None, max_length=500)
    ejecutable: Optional[str] = Field(default=None, max_length=260)
    wcf: Optional[str] = Field(default=None, max_length=120)
    basedir: Optional[str] = Field(default=None, max_length=32)
    compania: Optional[str] = Field(default=None, max_length=32)
    modo_completo: Optional[bool] = None
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class ExternalLaunchRedeemPayload(BaseModel):
    token: str = Field(min_length=20, max_length=256)


class SupplierPayload(BaseModel):
    codigo: str = Field(min_length=2, max_length=40)
    nombre: str = Field(min_length=2, max_length=160)
    ruc: Optional[str] = Field(default=None, max_length=32)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class PurchaseOrderPayload(BaseModel):
    numero: str = Field(min_length=2, max_length=40)
    proveedor_id: int = Field(ge=1)
    fecha_entrega: Optional[str] = Field(default=None, max_length=32)
    monto_total: float = Field(gt=0, le=1_000_000_000)
    moneda: str = Field(default="USD", min_length=3, max_length=3)


class PurchaseOrderStatusPayload(BaseModel):
    estado: Literal["BORRADOR", "APROBADA", "RECIBIDA", "CANCELADA"]


class MenuPayload(BaseModel):
    codigo: str = Field(min_length=2, max_length=64)
    nombre: str = Field(min_length=2, max_length=120)
    portal_id: Optional[int] = Field(default=None, ge=1)
    modulo_id: Optional[int] = Field(default=None, ge=1)
    menu_padre_id: Optional[int] = Field(default=None, ge=1)
    icono: Optional[str] = Field(default=None, max_length=50)
    orden: int = Field(default=0, ge=0)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)
    url: Optional[str] = Field(default=None, max_length=255)
    componente: Optional[str] = Field(default=None, max_length=255)
    abre_nueva_pestana: bool = Field(default=False)
    requiere_log: bool = Field(default=True)


class ModulePayload(BaseModel):
    portal_id: int = Field(ge=1)
    codigo: str = Field(min_length=2, max_length=64)
    nombre: str = Field(min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    icono: Optional[str] = Field(default=None, max_length=50)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class ModuleUpdatePayload(BaseModel):
    portal_id: Optional[int] = Field(default=None, ge=1)
    codigo: Optional[str] = Field(default=None, min_length=2, max_length=64)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    icono: Optional[str] = Field(default=None, max_length=50)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)


class OptionPayload(BaseModel):
    menu_id: int = Field(ge=1)
    codigo: str = Field(min_length=2, max_length=64)
    nombre: str = Field(min_length=2, max_length=120)
    tipo: str = Field(min_length=2, max_length=40)
    url: Optional[str] = Field(default=None, max_length=255)
    componente: Optional[str] = Field(default=None, max_length=255)
    abre_nueva_pestana: bool = Field(default=False)
    requiere_log: bool = Field(default=True)
    estado: str = Field(default="ACTIVO", min_length=2, max_length=20)


class OptionUpdatePayload(BaseModel):
    menu_id: Optional[int] = Field(default=None, ge=1)
    codigo: Optional[str] = Field(default=None, min_length=2, max_length=64)
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=120)
    tipo: Optional[str] = Field(default=None, min_length=2, max_length=40)
    url: Optional[str] = Field(default=None, max_length=255)
    componente: Optional[str] = Field(default=None, max_length=255)
    abre_nueva_pestana: Optional[bool] = Field(default=None)
    requiere_log: Optional[bool] = Field(default=None)
    estado: Optional[str] = Field(default=None, min_length=2, max_length=20)


class LogAccessPayload(BaseModel):
    usuario_id: Optional[int] = Field(default=None, ge=1)
    rol_id: Optional[int] = Field(default=None, ge=1)
    portal_id: Optional[int] = Field(default=None, ge=1)
    modulo_id: Optional[int] = Field(default=None, ge=1)
    menu_id: Optional[int] = Field(default=None, ge=1)
    opcion_id: Optional[int] = Field(default=None, ge=1)
    programa_nombre: Optional[str] = Field(default=None, max_length=255)
    programa_url: Optional[str] = Field(default=None, max_length=255)
    hora_inicio: Optional[str] = Field(default=None, max_length=32)
    hora_fin: Optional[str] = Field(default=None, max_length=32)
    duracion_segundos: Optional[int] = Field(default=None, ge=0)
    estado: str = Field(default="EXITOSO", min_length=2, max_length=20)
    ip: Optional[str] = Field(default=None, max_length=64)
    equipo: Optional[str] = Field(default=None, max_length=120)
    navegador: Optional[str] = Field(default=None, max_length=120)
    mensaje_error: Optional[str] = Field(default=None, max_length=255)


for _model in (
    LoginPayload,
    UsuarioCreate,
    UsuarioUpdate,
    ChangePasswordPayload,
    CredentialCodeRedeemPayload,
    RolePayload,
    RoleUpdatePayload,
    GroupPayload,
    GroupUpdatePayload,
    AssignmentPayload,
    PortalPayload,
    PortalUpdatePayload,
    PermissionAssignmentPayload,
    PortalAuthorizationPayload,
    LaunchTicketPayload,
    ExternalAccessPayload,
    ExternalLaunchRedeemPayload,
    SupplierPayload,
    PurchaseOrderPayload,
    PurchaseOrderStatusPayload,
    MenuPayload,
    ModulePayload,
    ModuleUpdatePayload,
    OptionPayload,
    OptionUpdatePayload,
    LogAccessPayload,
):
    _model.model_rebuild()


ROLE_PORTAL_PRIORITY = {
    "SUPER_ADMIN": "Plataforma Corporativa",
    "ADMIN": "Plataforma Corporativa",
    "GERENTE": "Plataforma Corporativa",
    "CONTADOR": "Plataforma Corporativa",
    "BASICO": "Plataforma Corporativa",
    "INVITADO": "Plataforma Corporativa",
}

ROLE_NAME_PRIORITY = {
    "Super Administrador": "Plataforma Corporativa",
    "Administrador": "Plataforma Corporativa",
    "Gerente": "Plataforma Corporativa",
    "Contador": "Plataforma Corporativa",
    "Usuario Basico": "Plataforma Corporativa",
    "Invitado": "Plataforma Corporativa",
}


def normalize_estado(value: str | None, default: str = "ACTIVO") -> str:
    normalized = str(value or default).strip().upper()
    return normalized or default


def is_valid_email(value: str) -> bool:
    value = value.strip()
    return "@" in value and "." in value and " " not in value


def is_valid_code(value: str) -> bool:
    value = value.strip().upper()
    return bool(value) and all(char.isalnum() or char == "_" for char in value)


def is_safe_destination_url(value: str | None) -> bool:
    candidate = (value or "").strip()
    if not candidate:
        return True
    if candidate.startswith("//"):
        return False
    if candidate.startswith("/"):
        return True
    parsed = urlsplit(candidate)
    return (
        parsed.scheme in {"http", "https"}
        and bool(parsed.hostname)
        and parsed.username is None
        and parsed.password is None
    )


def status_to_bool(value: str | None) -> bool:
    return normalize_estado(value) == "ACTIVO"


def get_user_roles(usuario_id: int) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT r.id, r.codigo, r.nombre, r.descripcion, r.estado
        FROM usuarios_roles ur
        JOIN roles r ON r.id = ur.rol_id
        WHERE ur.usuario_id = ?
        ORDER BY r.nombre
        """,
        (usuario_id,),
    )


def get_user_groups(usuario_id: int) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT g.id, g.codigo, g.nombre, g.descripcion, g.estado
        FROM usuarios_grupos ug
        JOIN grupos g ON g.id = ug.grupo_id
        WHERE ug.usuario_id = ?
        ORDER BY g.nombre
        """,
        (usuario_id,),
    )


def get_active_option_by_code(codigo: str) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT o.id, o.menu_id, o.codigo, o.nombre, o.tipo, o.url, o.componente,
               me.codigo AS menu_codigo, me.nombre AS menu_nombre,
               me.portal_id, p.codigo AS portal_codigo, p.nombre AS portal_nombre
        FROM opciones_programa o
        JOIN menus me ON me.id = o.menu_id
        JOIN portales p ON p.id = me.portal_id
        WHERE o.codigo = ?
          AND o.estado = 'ACTIVO'
          AND me.estado = 'ACTIVO'
          AND p.estado = 'ACTIVO'
        LIMIT 1
        """,
        (codigo.strip().upper(),),
    )


def get_access_source_version() -> int:
    row = fetch_one("SELECT version FROM access_meta WHERE id = 1")
    return int(row["version"]) if row else 1


def compute_access_snapshot() -> tuple[
    dict[int, list[dict[str, Any]]],
    dict[int, dict[str, Any]],
    list[dict[str, Any]],
]:
    active_user_rows = fetch_all("""
        SELECT id, usuario_login, nombre, correo, cargo, estado
        FROM usuarios
        WHERE estado = 'ACTIVO'
        ORDER BY id
        """)
    active_users = [int(row["id"]) for row in active_user_rows]
    roles_by_user: dict[int, list[dict[str, Any]]] = {}
    for row in fetch_all("""
        SELECT ur.usuario_id, r.id, r.codigo, r.nombre, r.descripcion, r.estado
        FROM usuarios_roles ur
        JOIN roles r ON r.id = ur.rol_id
        WHERE r.estado = 'ACTIVO'
        ORDER BY r.nombre
        """):
        roles_by_user.setdefault(int(row["usuario_id"]), []).append(
            {
                "id": row["id"],
                "codigo": row["codigo"],
                "nombre": row["nombre"],
                "descripcion": row["descripcion"],
                "estado": row["estado"],
            }
        )
    groups_by_user: dict[int, list[dict[str, Any]]] = {}
    for row in fetch_all("""
        SELECT ug.usuario_id, g.id, g.codigo, g.nombre, g.descripcion, g.estado
        FROM usuarios_grupos ug
        JOIN grupos g ON g.id = ug.grupo_id
        WHERE g.estado = 'ACTIVO'
        ORDER BY g.nombre
        """):
        groups_by_user.setdefault(int(row["usuario_id"]), []).append(
            {
                "id": row["id"],
                "codigo": row["codigo"],
                "nombre": row["nombre"],
                "descripcion": row["descripcion"],
                "estado": row["estado"],
            }
        )
    user_meta = {
        int(row["id"]): {
            **row,
            "roles": roles_by_user.get(int(row["id"]), []),
            "grupos": groups_by_user.get(int(row["id"]), []),
        }
        for row in active_user_rows
    }
    menus = list_menus()
    options = fetch_all("""
        SELECT o.id, o.menu_id, o.codigo, o.nombre, o.tipo, o.url, o.componente,
               me.codigo AS menu_codigo, me.nombre AS menu_nombre,
               me.portal_id, me.modulo_id,
               p.codigo AS portal_codigo, p.nombre AS portal_nombre,
               p.url_base AS portal_url, p.tipo AS portal_tipo
        FROM opciones_programa o
        JOIN menus me ON me.id = o.menu_id
        JOIN portales p ON p.id = me.portal_id
        WHERE o.estado = 'ACTIVO'
          AND me.estado = 'ACTIVO'
          AND p.estado = 'ACTIVO'
        ORDER BY me.orden, o.id
        """)
    user_permissions: dict[tuple[int, int], str] = {
        (int(row["usuario_id"]), int(row["opcion_id"])): str(row["permiso"])
        for row in fetch_all("SELECT usuario_id, opcion_id, permiso FROM permisos_usuario")
    }
    group_permissions: dict[tuple[int, int], list[str]] = {}
    for row in fetch_all("""
        SELECT ug.usuario_id, pg.opcion_id, pg.permiso
        FROM usuarios_grupos ug
        JOIN grupos g ON g.id = ug.grupo_id
        JOIN permisos_grupo pg ON pg.grupo_id = g.id
        WHERE g.estado = 'ACTIVO'
        """):
        group_permissions.setdefault(
            (int(row["usuario_id"]), int(row["opcion_id"])),
            [],
        ).append(str(row["permiso"]))
    role_permissions: dict[tuple[int, int], list[str]] = {}
    for row in fetch_all("""
        SELECT ur.usuario_id, pr.opcion_id, pr.permiso
        FROM usuarios_roles ur
        JOIN roles r ON r.id = ur.rol_id
        JOIN permisos_rol pr ON pr.rol_id = r.id
        WHERE r.estado = 'ACTIVO'
        """):
        role_permissions.setdefault(
            (int(row["usuario_id"]), int(row["opcion_id"])),
            [],
        ).append(str(row["permiso"]))

    snapshot: dict[int, list[dict[str, Any]]] = {user_id: [] for user_id in active_users}
    for user_id in active_users:
        for option in options:
            option_id = int(option["id"])
            result = resolve_permissions(
                user_permissions=user_permissions.get((user_id, option_id)),
                group_permissions=group_permissions.get((user_id, option_id), ()),
                role_permissions=role_permissions.get((user_id, option_id), ()),
            )
            if result.permission in {ALLOWED, READ_ONLY}:
                snapshot[user_id].append(
                    {
                        **option,
                        "permiso": result.permission,
                        "origen": result.source,
                    }
                )
    return snapshot, user_meta, menus


def rebuild_access_dw(
    snapshot: dict[int, list[dict[str, Any]]],
    source_version: int,
) -> None:
    global ACCESS_CACHE_BUILT_AT
    ACCESS_DW_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ACCESS_DW_PATH)
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS dw_meta (
              key TEXT PRIMARY KEY,
              value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS dw_user_access (
              usuario_id INTEGER NOT NULL,
              option_id INTEGER NOT NULL,
              option_codigo TEXT NOT NULL,
              option_nombre TEXT NOT NULL,
              option_tipo TEXT NOT NULL,
              option_url TEXT,
              option_componente TEXT,
              menu_id INTEGER NOT NULL,
              menu_codigo TEXT NOT NULL,
              menu_nombre TEXT NOT NULL,
              portal_id INTEGER NOT NULL,
              portal_codigo TEXT NOT NULL,
              portal_nombre TEXT NOT NULL,
              portal_url TEXT,
              portal_tipo TEXT NOT NULL,
              module_id INTEGER,
              permission TEXT NOT NULL,
              permission_source TEXT NOT NULL,
              PRIMARY KEY (usuario_id, option_codigo)
            );
            CREATE INDEX IF NOT EXISTS idx_dw_access_portal
              ON dw_user_access(usuario_id, portal_codigo);
            """)
        built_at = now_iso()
        rows = []
        for user_id, accessible in snapshot.items():
            for option in accessible:
                rows.append(
                    (
                        user_id,
                        int(option["id"]),
                        option["codigo"],
                        option["nombre"],
                        option["tipo"],
                        option.get("url"),
                        option.get("componente"),
                        int(option["menu_id"]),
                        option["menu_codigo"],
                        option["menu_nombre"],
                        int(option["portal_id"]),
                        option["portal_codigo"],
                        option["portal_nombre"],
                        option.get("portal_url"),
                        option["portal_tipo"],
                        option.get("modulo_id"),
                        option["permiso"],
                        option["origen"],
                    )
                )
        with conn:
            conn.execute("DELETE FROM dw_user_access")
            conn.executemany(
                """
                INSERT INTO dw_user_access (
                  usuario_id, option_id, option_codigo, option_nombre, option_tipo,
                  option_url, option_componente, menu_id, menu_codigo, menu_nombre,
                  portal_id, portal_codigo, portal_nombre, portal_url, portal_tipo,
                  module_id, permission, permission_source
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            conn.execute(
                """
                INSERT INTO dw_meta (key, value) VALUES
                  ('source_version', ?),
                  ('built_at', ?),
                  ('source_database', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (str(source_version), built_at, str(DB_PATH)),
            )
        ACCESS_CACHE_BUILT_AT = built_at
    finally:
        conn.close()


def refresh_access_dw(*, force: bool = False) -> bool:
    global ACCESS_CACHE_VERSION, ACCESS_CACHE_USERS, ACCESS_CACHE_USER_META
    global ACCESS_CACHE_MENUS
    source_version = get_access_source_version()
    if not force and source_version == ACCESS_CACHE_VERSION:
        return False
    with ACCESS_CACHE_LOCK:
        if not force and source_version == ACCESS_CACHE_VERSION:
            return False
        snapshot, user_meta, menus = compute_access_snapshot()
        rebuild_access_dw(snapshot, source_version)
        ACCESS_CACHE_VERSION = source_version
        ACCESS_CACHE_USERS = snapshot
        ACCESS_CACHE_USER_META = user_meta
        ACCESS_CACHE_MENUS = menus
    return True


def ensure_access_dw_current() -> None:
    if get_access_source_version() != ACCESS_CACHE_VERSION:
        refresh_access_dw()


def effective_permission(
    usuario_id: int,
    option_code: str,
) -> tuple[str, str]:
    ensure_access_dw_current()
    normalized_code = option_code.strip().upper()
    for option in ACCESS_CACHE_USERS.get(usuario_id, ()):
        if str(option["codigo"]).upper() == normalized_code:
            return str(option["permiso"]), str(option["origen"])
    return DENIED, "default"


def user_accessible_options(
    usuario_id: int,
    *,
    ensure_current: bool = True,
) -> list[dict[str, Any]]:
    if ensure_current:
        ensure_access_dw_current()
    return [dict(option) for option in ACCESS_CACHE_USERS.get(usuario_id, ())]


def user_navigation_options(
    usuario_id: int,
    *,
    ensure_current: bool = True,
) -> list[dict[str, Any]]:
    accessible = user_accessible_options(
        usuario_id,
        ensure_current=ensure_current,
    )
    has_admin_access = any(
        str(option["portal_codigo"]).upper() == "ACCESOS"
        and str(option["codigo"]).upper() != "OP_DASH"
        for option in accessible
    )
    return [
        option
        for option in accessible
        if not (
            str(option["portal_codigo"]).upper() == "ACCESOS"
            and str(option["codigo"]).upper() == "OP_DASH"
            and not has_admin_access
        )
    ]


def user_menu_tree(
    usuario_id: int,
    *,
    ensure_current: bool = True,
) -> list[dict[str, object]]:
    accessible_options = user_navigation_options(
        usuario_id,
        ensure_current=ensure_current,
    )
    allowed_menu_ids = {int(option["menu_id"]) for option in accessible_options}
    menus = ACCESS_CACHE_MENUS
    menu_by_id = {int(menu["id"]): menu for menu in menus}
    visible_menu_ids = set(allowed_menu_ids)
    for menu_id in list(allowed_menu_ids):
        current = menu_by_id.get(menu_id)
        while current and current.get("menu_padre_id"):
            parent_id = int(current["menu_padre_id"])
            if parent_id in visible_menu_ids:
                break
            visible_menu_ids.add(parent_id)
            current = menu_by_id.get(parent_id)
    visible_items = [
        MenuItem(
            id=int(row["id"]),
            codigo=row["codigo"],
            nombre=row["nombre"],
            menu_padre_id=row.get("menu_padre_id"),
            icono=row.get("icono"),
            orden=int(row.get("orden") or 0),
            estado=row.get("estado") or "ACTIVO",
        )
        for row in menus
        if int(row["id"]) in visible_menu_ids and normalize_estado(row.get("estado")) == "ACTIVO"
    ]
    return build_menu_tree(visible_items)


def user_portals(
    usuario_id: int,
    *,
    ensure_current: bool = True,
) -> list[dict[str, Any]]:
    portals: dict[str, dict[str, Any]] = {}
    for option in user_navigation_options(
        usuario_id,
        ensure_current=ensure_current,
    ):
        code = str(option["portal_codigo"])
        destination = str(option.get("portal_url") or "").strip()
        if not is_safe_destination_url(destination):
            continue
        current = portals.setdefault(
            code,
            {
                "codigo": code,
                "nombre": option["portal_nombre"],
                "tipo": option["portal_tipo"],
                "destino": destination or None,
                "descripcion": "",
                "autorizado": True,
                "opciones": [],
            },
        )
        current["opciones"].append(
            {
                "codigo": option["codigo"],
                "nombre": option["nombre"],
                "permiso": option["permiso"],
                "url": option.get("url"),
            }
        )
    return list(portals.values())


def hash_launch_ticket(ticket: str) -> str:
    return hashlib.sha256(ticket.encode("utf-8")).hexdigest()


def append_launch_parameters(destination: str, ticket: str) -> str:
    parsed = urlsplit(destination)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["portal_ticket"] = ticket
    query["return_to"] = "/portal-corporativo/"
    return urlunsplit(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            urlencode(query),
            parsed.fragment,
        )
    )


def issue_launch_ticket(
    *,
    session_id: int,
    usuario_id: int,
    portal_codigo: str,
    recurso: str,
) -> str:
    raw_ticket = generate_token(32)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    expires = now + timedelta(seconds=LAUNCH_TICKET_TTL_SECONDS)
    execute(
        "DELETE FROM portal_launch_tickets WHERE expires_at < ?",
        (now.isoformat().replace("+00:00", "Z"),),
    )
    execute(
        """
        INSERT INTO portal_launch_tickets (
          ticket_hash, sesion_id, usuario_id, portal_codigo, recurso,
          return_to, issued_at, expires_at, consumed_at
        ) VALUES (?, ?, ?, ?, ?, '/portal-corporativo/', ?, ?, NULL)
        """,
        (
            hash_launch_ticket(raw_ticket),
            session_id,
            usuario_id,
            portal_codigo.strip().upper(),
            recurso,
            now.isoformat().replace("+00:00", "Z"),
            expires.isoformat().replace("+00:00", "Z"),
        ),
    )
    return raw_ticket


def issue_portal_sso_token(context: dict[str, Any], portal_codigo: str) -> str:
    """Emite una identidad firmada y efímera para módulos que no comparten red."""
    secret = SETTINGS.portal_sso_shared_secret.strip()
    if not secret:
        return ""
    usuario = context.get("usuario") or {}
    roles = context.get("roles") or []
    role_codes = {
        str(role.get("codigo") or "").upper()
        for role in roles
        if isinstance(role, dict)
    }
    issued_at = datetime.now(timezone.utc).replace(microsecond=0)
    payload = {
        "portal": portal_codigo.strip().upper(),
        "sub": str(usuario.get("usuario_login") or "").strip(),
        "email": str(usuario.get("correo") or "").strip().lower(),
        "name": str(usuario.get("nombre") or "").strip(),
        "admin": bool(role_codes & {"SUPER_ADMIN", "ADMIN"}),
        "iat": int(issued_at.timestamp()),
        "exp": int(
            (
                issued_at + timedelta(seconds=PORTAL_SSO_TOKEN_TTL_SECONDS)
            ).timestamp()
        ),
        "nonce": secrets.token_urlsafe(18),
    }
    encoded = (
        base64.urlsafe_b64encode(
            json.dumps(
                payload,
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode("utf-8")
        )
        .rstrip(b"=")
        .decode("ascii")
    )
    signature = hmac.new(
        secret.encode("utf-8"),
        encoded.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    return f"{encoded}.{signature}"


def module_access_context(
    usuario_id: int,
    portal_codigo: str,
    *,
    ensure_current: bool = True,
) -> dict[str, Any]:
    if ensure_current:
        ensure_access_dw_current()
    normalized = portal_codigo.strip().upper()
    portals = user_portals(usuario_id, ensure_current=False)
    portal = next(
        (item for item in portals if str(item["codigo"]).upper() == normalized),
        None,
    )
    if portal is None:
        raise HTTPException(
            status_code=403,
            detail="El usuario no tiene acceso vigente a este portal.",
        )
    cached_user = validate_active_row(
        ACCESS_CACHE_USER_META.get(usuario_id),
        "Usuario",
    )
    accesses = [
        {
            **option,
            "puede_gestionar": option.get("permiso") == ALLOWED,
        }
        for option in portal.get("opciones", [])
    ]
    return {
        "usuario": {
            "id": cached_user["id"],
            "usuario_login": cached_user.get("usuario_login"),
            "nombre": cached_user["nombre"],
            "correo": cached_user["correo"],
            "cargo": cached_user["cargo"],
            "estado": cached_user["estado"],
        },
        "roles": cached_user["roles"],
        "grupos": cached_user["grupos"],
        "portal": {
            "codigo": portal["codigo"],
            "nombre": portal["nombre"],
            "tipo": portal["tipo"],
            "destino": portal["destino"],
        },
        "accesos": accesses,
        "return_to": "/portal-corporativo/",
        "access_version": ACCESS_CACHE_VERSION,
    }


def ensure_password_current(session: dict[str, Any]) -> None:
    if session.get("must_change_password"):
        raise HTTPException(
            status_code=403,
            detail="Debes cambiar tu contrasena antes de continuar.",
        )


def require_permission(
    option_code: str,
    *,
    write: bool = False,
):
    def dependency(
        session: dict[str, Any] = Depends(session_from_request),
    ) -> dict[str, Any]:
        ensure_password_current(session)
        permission, source = effective_permission(
            int(session["usuario_id"]),
            option_code,
        )
        if permission == DENIED or (write and permission != ALLOWED):
            raise HTTPException(
                status_code=403,
                detail="No tienes permiso para realizar esta operacion.",
            )
        return {
            **session,
            "permiso_efectivo": permission,
            "permiso_origen": source,
        }

    return dependency


def pick_portal(roles: list[dict[str, Any]]) -> str:
    if not roles:
        return "Plataforma Corporativa"
    for role in roles:
        portal = ROLE_PORTAL_PRIORITY.get(role["codigo"], ROLE_NAME_PRIORITY.get(role["nombre"]))
        if portal:
            return portal
    return "Plataforma Corporativa"


def build_user_row(row: dict[str, Any]) -> dict[str, Any]:
    ensure_access_dw_current()
    roles = get_user_roles(int(row["id"]))
    groups = get_user_groups(int(row["id"]))
    role_name = roles[0]["nombre"] if roles else "Sin rol"
    return {
        "id": row["id"],
        "usuario_login": row.get("usuario_login"),
        "nombre": row["nombre"],
        "correo": row["correo"],
        "must_change_password": bool(row.get("must_change_password")),
        "cargo": row.get("cargo") or "",
        "estado": row.get("estado") or "ACTIVO",
        "avatar_url": row.get("avatar_url"),
        "fecha_creacion": row.get("fecha_creacion"),
        "ultimo_acceso": row.get("ultimo_acceso"),
        "rol": role_name,
        "portal": pick_portal(roles),
        "roles": [role["nombre"] for role in roles],
        "grupos": [group["nombre"] for group in groups],
        "accesos_modulos": user_module_access(int(row["id"])),
        "accesos_externos": [
            {
                "sistema": access["sistema"],
                "nombre": access["nombre"],
                "usuario_externo": access["usuario_externo"],
                "estado": access["estado"],
            }
            for access in get_external_accesses(int(row["id"]))
            if access["configurado"]
        ],
    }


def list_users() -> list[dict[str, Any]]:
    ensure_access_dw_current()
    rows = fetch_all("""
        SELECT id, usuario_login, nombre, correo, must_change_password, cargo, estado, avatar_url,
               fecha_creacion, ultimo_acceso
        FROM usuarios
        ORDER BY id
        """)
    return [build_user_row(row) for row in rows]


def list_roles() -> list[dict[str, Any]]:
    roles = fetch_all("""
        SELECT id, codigo, nombre, descripcion, estado
        FROM roles
        ORDER BY nombre
        """)
    for role in roles:
        role["usuarios"] = fetch_one(
            "SELECT COUNT(*) AS total FROM usuarios_roles WHERE rol_id = ?",
            (role["id"],),
        )["total"]
    return roles


def list_groups() -> list[dict[str, Any]]:
    groups = fetch_all("""
        SELECT id, codigo, nombre, descripcion, estado
        FROM grupos
        ORDER BY nombre
        """)
    for group in groups:
        group["usuarios"] = fetch_one(
            "SELECT COUNT(*) AS total FROM usuarios_grupos WHERE grupo_id = ?",
            (group["id"],),
        )["total"]
    return groups


def list_portals() -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT id, codigo, nombre, tipo, url_base, estado
        FROM portales
        ORDER BY id
        """)


def list_modules() -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT m.id, m.portal_id, m.codigo, m.nombre, m.descripcion, m.icono, m.estado,
               p.nombre AS portal
        FROM modulos m
        JOIN portales p ON p.id = m.portal_id
        ORDER BY m.id
        """)


def list_options() -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT o.id, o.menu_id, o.codigo, o.nombre, o.tipo, o.url, o.componente,
               o.abre_nueva_pestana, o.requiere_log, o.estado,
               me.nombre AS menu,
               p.nombre AS portal,
               m.nombre AS modulo
        FROM opciones_programa o
        JOIN menus me ON me.id = o.menu_id
        LEFT JOIN portales p ON p.id = me.portal_id
        LEFT JOIN modulos m ON m.id = me.modulo_id
        ORDER BY o.id
        """)


def list_sessions() -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT s.id, s.usuario_id, s.inicio, s.fin, s.estado, s.ip, s.equipo, s.navegador,
               COALESCE(u.nombre, 'Sistema') AS usuario,
               COALESCE(u.correo, '') AS correo
        FROM sesiones s
        LEFT JOIN usuarios u ON u.id = s.usuario_id
        ORDER BY datetime(s.inicio) DESC, s.id DESC
        """)


def list_menus() -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT me.id, me.portal_id, me.modulo_id, me.menu_padre_id, me.codigo, me.nombre,
               me.icono, me.orden, me.estado,
               p.nombre AS portal,
               m.nombre AS modulo
        FROM menus me
        LEFT JOIN portales p ON p.id = me.portal_id
        LEFT JOIN modulos m ON m.id = me.modulo_id
        ORDER BY me.orden, me.id
        """)


def get_module_by_id(modulo_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT m.id, m.portal_id, m.codigo, m.nombre, m.descripcion, m.icono, m.estado,
               p.nombre AS portal
        FROM modulos m
        JOIN portales p ON p.id = m.portal_id
        WHERE m.id = ?
        """,
        (modulo_id,),
    )


def get_option_by_id(opcion_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT o.id, o.menu_id, o.codigo, o.nombre, o.tipo, o.url, o.componente,
               o.abre_nueva_pestana, o.requiere_log, o.estado
        FROM opciones_programa o
        WHERE o.id = ?
        """,
        (opcion_id,),
    )


def list_menu_tree() -> list[dict[str, object]]:
    menus = [
        MenuItem(
            id=int(row["id"]),
            codigo=row["codigo"],
            nombre=row["nombre"],
            menu_padre_id=row.get("menu_padre_id"),
            icono=row.get("icono"),
            orden=int(row.get("orden") or 0),
            estado=row.get("estado") or "ACTIVO",
        )
        for row in list_menus()
    ]
    return build_menu_tree(menus)


def dashboard_summary() -> dict[str, int]:
    resumen = fetch_one("""
        SELECT
          (SELECT COUNT(*) FROM usuarios) AS usuarios_totales,
          (SELECT COUNT(*) FROM roles) AS roles_creados,
          (SELECT COUNT(*) FROM modulos) AS modulos_disponibles,
          (SELECT COUNT(*) FROM sesiones WHERE estado = 'ACTIVA') AS sesiones_activas,
          (SELECT COUNT(*) FROM portales WHERE estado = 'ACTIVO') AS portales_conectados,
          (SELECT COUNT(*) FROM usuarios WHERE estado = 'ACTIVO') AS usuarios_activos,
          (SELECT COUNT(*) FROM usuarios WHERE estado <> 'ACTIVO') AS usuarios_inactivos,
          (SELECT COUNT(*) FROM roles WHERE estado = 'ACTIVO') AS roles_activos,
          (SELECT COUNT(*) FROM roles WHERE estado <> 'ACTIVO') AS roles_inactivos
        """)
    return {
        "usuarios_totales": int(resumen["usuarios_totales"] or 0),
        "roles_creados": int(resumen["roles_creados"] or 0),
        "modulos": int(resumen["modulos_disponibles"] or 0),
        "sesiones_activas": int(resumen["sesiones_activas"] or 0),
        "portales": int(resumen["portales_conectados"] or 0),
        "usuarios_activos": int(resumen["usuarios_activos"] or 0),
        "usuarios_inactivos": int(resumen["usuarios_inactivos"] or 0),
        "roles_activos": int(resumen["roles_activos"] or 0),
        "roles_inactivos": int(resumen["roles_inactivos"] or 0),
    }


def activity_rows(limit: int = 20) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT la.id, la.usuario_id, la.fecha_hora, la.accion, la.detalle, la.ip, la.equipo,
               COALESCE(u.nombre, 'Sistema') AS usuario
        FROM log_actividad la
        LEFT JOIN usuarios u ON u.id = la.usuario_id
        ORDER BY datetime(la.fecha_hora) DESC, la.id DESC
        LIMIT ?
        """,
        (limit,),
    )


def access_rows(limit: int = 25) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT la.*, COALESCE(u.nombre, 'Sistema') AS usuario, COALESCE(r.nombre, '') AS rol_nombre
        FROM log_accesos la
        LEFT JOIN usuarios u ON u.id = la.usuario_id
        LEFT JOIN roles r ON r.id = la.rol_id
        ORDER BY la.id DESC
        LIMIT ?
        """,
        (limit,),
    )


def add_activity(
    usuario_id: int | None,
    accion: str,
    detalle: str | None = None,
    ip: str | None = None,
    equipo: str | None = None,
) -> None:
    execute(
        """
        INSERT INTO log_actividad (usuario_id, fecha_hora, accion, detalle, ip, equipo)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (usuario_id, now_iso(), accion, detalle, ip, equipo),
    )


def add_access_log(payload: LogAccessPayload) -> int:
    return execute(
        """
        INSERT INTO log_accesos (
          usuario_id, rol_id, portal_id, modulo_id, menu_id, opcion_id,
          programa_nombre, programa_url, fecha_acceso, hora_inicio, hora_fin,
          duracion_segundos, estado, ip, equipo, navegador, mensaje_error
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.usuario_id,
            payload.rol_id,
            payload.portal_id,
            payload.modulo_id,
            payload.menu_id,
            payload.opcion_id,
            payload.programa_nombre,
            payload.programa_url,
            now_date(),
            payload.hora_inicio or now_time(),
            payload.hora_fin,
            payload.duracion_segundos,
            payload.estado,
            payload.ip,
            payload.equipo,
            payload.navegador,
            payload.mensaje_error,
        ),
    )


def find_open_access_log(
    usuario_id: int, programa_url: str | None, programa_nombre: str | None
) -> dict[str, Any] | None:
    url = (programa_url or "").strip()
    nombre = (programa_nombre or "").strip()
    if url:
        row = fetch_one(
            """
            SELECT *
            FROM log_accesos
            WHERE usuario_id = ? AND programa_url = ? AND hora_fin IS NULL
            ORDER BY id DESC
            LIMIT 1
            """,
            (usuario_id, url),
        )
        if row:
            return row
    if nombre:
        return fetch_one(
            """
            SELECT *
            FROM log_accesos
            WHERE usuario_id = ? AND programa_nombre = ? AND hora_fin IS NULL
            ORDER BY id DESC
            LIMIT 1
            """,
            (usuario_id, nombre),
        )
    return None


def close_access_log(payload: LogAccessPayload, estado: str) -> int:
    hora_inicio = (payload.hora_inicio or now_time()).strip()
    hora_fin = (payload.hora_fin or now_time()).strip()
    inicio_dt = parse_time_reference(hora_inicio)
    fin_dt = parse_time_reference(hora_fin)
    duracion = payload.duracion_segundos
    if duracion is None:
        duracion = int(max((fin_dt - inicio_dt).total_seconds(), 0))
    open_log = find_open_access_log(
        payload.usuario_id, payload.programa_url, payload.programa_nombre
    )
    if open_log:
        execute(
            """
            UPDATE log_accesos
            SET rol_id = ?, portal_id = ?, modulo_id = ?, menu_id = ?, opcion_id = ?,
                programa_nombre = ?, programa_url = ?, hora_inicio = ?, hora_fin = ?,
                duracion_segundos = ?, estado = ?, ip = ?, equipo = ?, navegador = ?,
                mensaje_error = ?
            WHERE id = ?
            """,
            (
                payload.rol_id,
                payload.portal_id,
                payload.modulo_id,
                payload.menu_id,
                payload.opcion_id,
                payload.programa_nombre,
                payload.programa_url,
                hora_inicio,
                hora_fin,
                duracion,
                estado,
                payload.ip,
                payload.equipo,
                payload.navegador,
                payload.mensaje_error,
                open_log["id"],
            ),
        )
        return int(open_log["id"])
    payload.hora_inicio = hora_inicio
    payload.hora_fin = hora_fin
    payload.duracion_segundos = duracion
    payload.estado = estado
    return add_access_log(payload)


def request_client_ip(request: Request) -> str | None:
    if request.client and request.client.host:
        return request.client.host
    return None


def login_attempt_key(correo: str, request: Request) -> str:
    return f"{(request_client_ip(request) or 'unknown')}:{correo.strip().lower()}"


def enforce_login_rate_limit(key: str) -> None:
    now = datetime.now(timezone.utc)
    with LOGIN_FAILURES_LOCK:
        count, updated_at = LOGIN_FAILURES.get(key, (0, now))
        if now - updated_at > LOGIN_FAILURE_WINDOW:
            LOGIN_FAILURES.pop(key, None)
            return
        if count >= LOGIN_MAX_FAILURES:
            raise HTTPException(
                status_code=429,
                detail="Demasiados intentos fallidos. Espera antes de reintentar.",
            )


def register_login_failure(key: str) -> None:
    now = datetime.now(timezone.utc)
    with LOGIN_FAILURES_LOCK:
        count, updated_at = LOGIN_FAILURES.get(key, (0, now))
        if now - updated_at > LOGIN_FAILURE_WINDOW:
            count = 0
        LOGIN_FAILURES[key] = (count + 1, now)


def clear_login_failures(key: str) -> None:
    with LOGIN_FAILURES_LOCK:
        LOGIN_FAILURES.pop(key, None)


def session_from_request(
    request: Request,
    session_cookie: Optional[str] = Security(SESSION_COOKIE_SECURITY),
    header_token_value: Optional[str] = Security(SESSION_HEADER_SECURITY),
) -> dict[str, Any]:
    cookie_token = (session_cookie or request.cookies.get(SESSION_COOKIE) or "").strip()
    header_token = (header_token_value or request.headers.get("X-Session-Token") or "").strip()
    token = cookie_token or header_token
    if not token:
        raise HTTPException(status_code=401, detail="Sesion requerida.")
    session_row = get_session_by_token(token)
    if session_row is None:
        raise HTTPException(status_code=401, detail="Sesion invalida o expirada.")
    if normalize_estado(session_row.get("estado"), "ACTIVA") != "ACTIVA":
        raise HTTPException(status_code=401, detail="Sesion invalida o expirada.")
    if is_session_expired(session_row):
        expire_session(token, session_row)
        raise HTTPException(
            status_code=401,
            detail="Sesion expirada. Vuelve a iniciar sesion.",
        )
    if normalize_estado(session_row.get("usuario_estado"), "INACTIVO") != "ACTIVO":
        close_existing_sessions(int(session_row["usuario_id"]))
        raise HTTPException(status_code=401, detail="Usuario inactivo.")
    if cookie_token and not header_token and request.method in MUTATING_METHODS:
        header_csrf = (request.headers.get(CSRF_HEADER) or "").strip()
        session_csrf = str(session_row.get("csrf_token") or "").strip()
        if (
            not header_csrf
            or not session_csrf
            or not hmac.compare_digest(header_csrf, session_csrf)
        ):
            raise HTTPException(
                status_code=403,
                detail="Token CSRF ausente o invalido.",
            )
    return {
        "token": token,
        "session_id": int(session_row["id"]),
        "usuario_id": int(session_row["usuario_id"]),
        "nombre": session_row.get("usuario_nombre") or "",
        "correo": session_row.get("usuario_correo") or "",
        "inicio": session_row.get("inicio") or now_iso(),
        "ip": session_row.get("ip"),
        "equipo": session_row.get("equipo"),
        "navegador": session_row.get("navegador"),
        "auth_transport": "cookie" if cookie_token and not header_token else "header",
        "must_change_password": bool(session_row.get("must_change_password")),
    }


def close_existing_sessions(usuario_id: int, keep_token: str | None = None) -> None:
    active_sessions = fetch_all(
        "SELECT token FROM sesiones WHERE usuario_id = ? AND estado = 'ACTIVA'",
        (usuario_id,),
    )
    for row in active_sessions:
        token = str(row.get("token") or "").strip()
        if not token or token == keep_token:
            continue
        execute(
            """
            UPDATE sesiones
            SET fin = ?, estado = 'CERRADA'
            WHERE token = ? AND estado = 'ACTIVA'
            """,
            (now_iso(), token),
        )


def unique_email_exists(correo: str, usuario_id: int | None = None) -> bool:
    params: tuple[Any, ...]
    if usuario_id is None:
        params = (correo,)
        sql = "SELECT 1 FROM usuarios WHERE lower(correo) = lower(?) LIMIT 1"
    else:
        params = (correo, usuario_id)
        sql = "SELECT 1 FROM usuarios WHERE lower(correo) = lower(?) AND id <> ? LIMIT 1"
    return fetch_one(sql, params) is not None


USERNAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{2,59}$")


def normalize_username(value: str | None) -> str:
    return str(value or "").strip().lower()


def is_valid_username(value: str) -> bool:
    return bool(USERNAME_PATTERN.fullmatch(value))


def unique_username_exists(usuario_login: str, usuario_id: int | None = None) -> bool:
    if usuario_id is None:
        return (
            fetch_one(
                "SELECT 1 FROM usuarios WHERE lower(usuario_login) = lower(?) LIMIT 1",
                (usuario_login,),
            )
            is not None
        )
    return (
        fetch_one(
            """
            SELECT 1 FROM usuarios
            WHERE lower(usuario_login) = lower(?) AND id <> ?
            LIMIT 1
            """,
            (usuario_login, usuario_id),
        )
        is not None
    )


def derive_username(correo: str, usuario_id: int | None = None) -> str:
    local = correo.split("@", 1)[0].lower()
    base = re.sub(r"[^a-z0-9._-]+", ".", local).strip("._-") or "usuario"
    if len(base) < 3:
        base = f"user.{base}"
    base = base[:52]
    if not unique_username_exists(base, usuario_id):
        return base
    for suffix in range(2, 1000):
        candidate = f"{base[:47]}.{suffix}"
        if not unique_username_exists(candidate, usuario_id):
            return candidate
    return f"{base[:45]}.{secrets.token_hex(3)}"


def module_access_catalog() -> list[dict[str, Any]]:
    rows = fetch_all(
        """
        SELECT p.codigo AS portal_codigo, p.nombre AS portal_nombre,
               o.codigo AS option_codigo
        FROM portales p
        JOIN menus me ON me.portal_id = p.id
        JOIN opciones_programa o ON o.menu_id = me.id
        WHERE p.estado = 'ACTIVO'
          AND me.estado = 'ACTIVO'
          AND o.estado = 'ACTIVO'
        ORDER BY p.id, me.orden, o.id
        """
    )
    grouped: dict[str, dict[str, Any]] = {}
    for row in rows:
        code = str(row["portal_codigo"]).upper()
        if code not in USER_MODULE_CODES:
            continue
        item = grouped.setdefault(
            code,
            {
                "codigo": code,
                "nombre": PORTAL_DISPLAY_LABELS.get(
                    code,
                    str(row["portal_nombre"]),
                ),
                "portal_nombre": str(row["portal_nombre"]),
                "opciones": [],
            },
        )
        option_code = str(row["option_codigo"]).upper()
        if option_code not in item["opciones"]:
            item["opciones"].append(option_code)
    order = {code: index for index, code in enumerate(PORTAL_DISPLAY_ORDER)}
    return sorted(
        grouped.values(),
        key=lambda item: (
            order.get(str(item["codigo"]), 999),
            str(item["portal_nombre"]),
        ),
    )


def user_module_access(usuario_id: int) -> list[dict[str, Any]]:
    ensure_access_dw_current()
    accessible_codes = {
        str(portal["codigo"]).upper()
        for portal in user_portals(usuario_id, ensure_current=False)
    }
    return [
        {
            "codigo": item["codigo"],
            "nombre": item["nombre"],
            "acceso": str(item["codigo"]).upper() in accessible_codes,
        }
        for item in module_access_catalog()
    ]


def user_inherits_option_access(usuario_id: int, option_id: int) -> bool:
    return (
        fetch_one(
            """
            SELECT 1
            FROM (
              SELECT pg.permiso
              FROM usuarios_grupos ug
              JOIN grupos g ON g.id = ug.grupo_id AND g.estado = 'ACTIVO'
              JOIN permisos_grupo pg ON pg.grupo_id = g.id
              WHERE ug.usuario_id = ? AND pg.opcion_id = ?
              UNION ALL
              SELECT pr.permiso
              FROM usuarios_roles ur
              JOIN roles r ON r.id = ur.rol_id AND r.estado = 'ACTIVO'
              JOIN permisos_rol pr ON pr.rol_id = r.id
              WHERE ur.usuario_id = ? AND pr.opcion_id = ?
            )
            WHERE permiso IN ('PERMITIDO', 'SOLO_LECTURA')
            LIMIT 1
            """,
            (usuario_id, option_id, usuario_id, option_id),
        )
        is not None
    )


def apply_user_module_access(usuario_id: int, allowed_codes: Iterable[str]) -> None:
    allowed = {normalize_username(code).upper() for code in allowed_codes if code}
    statements: list[tuple[str, tuple[Any, ...]]] = []
    for module in module_access_catalog():
        portal_code = str(module["codigo"]).upper()
        option_codes = [str(code).upper() for code in module["opciones"]]
        option_rows = fetch_all(
            """
            SELECT o.id, o.codigo
            FROM opciones_programa o
            JOIN menus me ON me.id = o.menu_id
            JOIN portales p ON p.id = me.portal_id
            WHERE p.codigo = ?
              AND o.estado = 'ACTIVO'
              AND me.estado = 'ACTIVO'
              AND p.estado = 'ACTIVO'
            """,
            (portal_code,),
        )
        option_ids = [int(row["id"]) for row in option_rows]
        if not option_ids:
            continue
        if portal_code not in allowed:
            for option_id in option_ids:
                current_user_permission = fetch_one(
                    """
                    SELECT permiso
                    FROM permisos_usuario
                    WHERE usuario_id = ? AND opcion_id = ?
                    """,
                    (usuario_id, option_id),
                )
                current_permission = (
                    str(current_user_permission["permiso"])
                    if current_user_permission
                    else None
                )
                if current_permission == DENIED:
                    continue
                if (
                    current_permission in {ALLOWED, READ_ONLY}
                    or user_inherits_option_access(usuario_id, option_id)
                ):
                    statements.append(
                        (
                            """
                            INSERT INTO permisos_usuario (usuario_id, opcion_id, permiso)
                            VALUES (?, ?, 'DENEGADO')
                            ON CONFLICT(usuario_id, opcion_id)
                            DO UPDATE SET permiso = 'DENEGADO'
                            """,
                            (usuario_id, option_id),
                        )
                    )
            continue
        grant_codes = MODULE_OPTION_DEFAULT_GRANTS.get(portal_code, option_codes)
        grant_code_set = {str(code).upper() for code in grant_codes}
        option_id_by_code = {
            str(row["codigo"]).upper(): int(row["id"]) for row in option_rows
        }
        for option_code, option_id in option_id_by_code.items():
            if option_code not in grant_code_set:
                continue
            statements.append(
                (
                    """
                    DELETE FROM permisos_usuario
                    WHERE usuario_id = ? AND opcion_id = ? AND permiso = 'DENEGADO'
                    """,
                    (usuario_id, option_id),
                )
            )
        for grant_code in grant_code_set:
            option_id = option_id_by_code.get(grant_code)
            if option_id is None:
                continue
            if user_inherits_option_access(usuario_id, option_id):
                continue
            statements.append(
                (
                    """
                    INSERT INTO permisos_usuario (usuario_id, opcion_id, permiso)
                    VALUES (?, ?, 'PERMITIDO')
                    ON CONFLICT(usuario_id, opcion_id)
                    DO UPDATE SET permiso = 'PERMITIDO'
                    """,
                    (usuario_id, option_id),
                )
            )
    execute_many(statements)


def credential_code_hash(usuario_id: int, codigo: str) -> str:
    return hashlib.sha256(f"credential:{usuario_id}:{codigo}".encode("utf-8")).hexdigest()


def send_credential_code_email(user: dict[str, Any], codigo: str) -> None:
    send_email(
        SETTINGS,
        to=str(user["correo"]),
        subject="Codigo de verificacion - Plataforma Corporativa",
        body=(
            f"Hola {user['nombre']},\n\n"
            "Se genero un codigo para cambiar la credencial de tu cuenta en "
            "Plastiempaques S.A.\n\n"
            f"Codigo: {codigo}\n"
            "Vigencia: 15 minutos\n\n"
            "Si no solicitaste este cambio, ignora este mensaje.\n\n"
            "Plataforma Corporativa\n"
            "Plastiempaques S.A."
        ),
    )


def get_user_by_id(usuario_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT id, usuario_login, nombre, correo, must_change_password, cargo, estado, avatar_url,
               fecha_creacion, ultimo_acceso, password_hash
        FROM usuarios
        WHERE id = ?
        """,
        (usuario_id,),
    )


def get_role_by_id(rol_id: int) -> dict[str, Any] | None:
    return fetch_one(
        "SELECT id, codigo, nombre, descripcion, estado FROM roles WHERE id = ?", (rol_id,)
    )


def get_group_by_id(grupo_id: int) -> dict[str, Any] | None:
    return fetch_one(
        "SELECT id, codigo, nombre, descripcion, estado FROM grupos WHERE id = ?", (grupo_id,)
    )


def get_menu_by_id(menu_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT id, portal_id, modulo_id, menu_padre_id, codigo, nombre, icono, orden, estado,
               url, componente, abre_nueva_pestana, requiere_log
        FROM menus
        WHERE id = ?
        """,
        (menu_id,),
    )


def validate_active_row(row: dict[str, Any] | None, entity_name: str) -> dict[str, Any]:
    if row is None:
        raise HTTPException(status_code=404, detail=f"{entity_name} no encontrado.")
    return row


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "version": app.version,
        "environment": SETTINGS.app_env,
        "frontend_ready": FRONTEND_DIR.exists(),
    }


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/portal-corporativo/", status_code=307)


@app.get("/portal", include_in_schema=False)
def portal() -> RedirectResponse:
    return RedirectResponse(url="/portal-corporativo/", status_code=307)


@app.get("/api/docs/openapi.json", include_in_schema=False)
def openapi_json() -> dict[str, Any]:
    return app.openapi()


def load_assets() -> None:
    if CORPORATE_DIR.exists():
        app.mount(
            "/portal-corporativo",
            StaticFiles(directory=str(CORPORATE_DIR), html=True),
            name="portal-corporativo",
        )
    if FRONTEND_DIR.exists():
        app.mount(
            "/accesos-menues",
            StaticFiles(directory=str(FRONTEND_DIR), html=True),
            name="accesos-menues",
        )
        app.mount(
            "/apps/accesos-menues/frontend",
            StaticFiles(directory=str(FRONTEND_DIR), html=True),
            name="accesos-menues-legacy-path",
        )
    if COMPRAS_FRONTEND_DIR.exists():
        app.mount(
            "/apps/compras/frontend",
            StaticFiles(directory=str(COMPRAS_FRONTEND_DIR), html=True),
            name="compras-frontend",
        )
    if PLATFORM_UI_DIR.exists():
        app.mount(
            "/shared-ui",
            StaticFiles(directory=str(PLATFORM_UI_DIR), html=True),
            name="platform-ui",
        )
    if FRONTEND_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="static")
    if ASSETS_DIR.exists():
        app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR), html=True), name="assets")


load_assets()


def set_session_cookies(response: Response, token: str, csrf_token: str) -> None:
    max_age = int(session_ttl().total_seconds())
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=max_age,
        httponly=True,
        secure=SETTINGS.cookie_secure,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        CSRF_COOKIE,
        csrf_token,
        max_age=max_age,
        httponly=False,
        secure=SETTINGS.cookie_secure,
        samesite="lax",
        path="/",
    )


def clear_session_cookies(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")


@app.post("/api/auth/login")
def login(
    payload: LoginPayload,
    request: Request,
    response: Response,
) -> dict[str, Any]:
    identifier = (payload.usuario or payload.correo or "").strip()
    rate_key = login_attempt_key(identifier, request)
    enforce_login_rate_limit(rate_key)
    if not identifier:
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Credenciales invalidas.")
    if "@" in identifier and not is_allowed_email_domain(identifier):
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Credenciales invalidas.")
    user_row = fetch_one(
        """
        SELECT id
        FROM usuarios
        WHERE lower(COALESCE(usuario_login, '')) = lower(?)
           OR lower(correo) = lower(?)
        ORDER BY CASE
          WHEN lower(COALESCE(usuario_login, '')) = lower(?) THEN 0
          ELSE 1
        END
        LIMIT 1
        """,
        (identifier, identifier, identifier),
    )
    user = get_user_by_id(int(user_row["id"])) if user_row else None
    if user is None or normalize_estado(user["estado"]) != "ACTIVO":
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Credenciales invalidas.")
    password_hash = user.get("password_hash") or ""
    if not verify_password(payload.password, password_hash):
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Credenciales invalidas.")
    clear_login_failures(rate_key)

    close_existing_sessions(int(user["id"]))
    token = generate_token()
    csrf_token = generate_token(24)
    roles = get_user_roles(int(user["id"]))
    groups = get_user_groups(int(user["id"]))
    started_at = now_iso()
    client_ip = request_client_ip(request)
    browser = (request.headers.get("user-agent") or "desconocido")[:120]
    execute(
        """
        INSERT INTO sesiones (
          token, csrf_token, usuario_id, inicio, fin, estado, ip, equipo, navegador
        )
        VALUES (?, ?, ?, ?, NULL, 'ACTIVA', ?, ?, ?)
        """,
        (
            token,
            csrf_token,
            user["id"],
            started_at,
            client_ip,
            "equipo-local",
            browser,
        ),
    )
    execute(
        "UPDATE usuarios SET ultimo_acceso = ? WHERE id = ?",
        (started_at, user["id"]),
    )
    add_activity(
        int(user["id"]),
        "Inicio de sesion",
        "Inicio de sesion exitoso",
        client_ip,
        "equipo-local",
    )
    add_access_log(
        LogAccessPayload(
            usuario_id=int(user["id"]),
            rol_id=roles[0]["id"] if roles else None,
            portal_id=1,
            modulo_id=1,
            menu_id=1,
            opcion_id=1,
            programa_nombre="Login",
            programa_url="/api/auth/login",
            hora_inicio=now_time(),
            hora_fin=now_time(),
            duracion_segundos=0,
            estado="EXITOSO",
            ip=client_ip,
            equipo="equipo-local",
            navegador=browser,
        )
    )
    set_session_cookies(response, token, csrf_token)
    return {
        "usuario_id": user["id"],
        "usuario_login": user.get("usuario_login"),
        "nombre": user["nombre"],
        "correo": user["correo"],
        "must_change_password": bool(user.get("must_change_password")),
        "roles": [role["nombre"] for role in roles],
        "grupos": [group["nombre"] for group in groups],
    }


@app.post("/api/auth/logout")
def logout(
    response: Response,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, str]:
    token = session.get("token")
    execute(
        """
        UPDATE sesiones
        SET fin = ?, estado = 'CERRADA'
        WHERE token = ? AND estado = 'ACTIVA'
        """,
        (now_iso(), token),
    )
    clear_session_cookies(response)
    add_activity(session["usuario_id"], "Cierre de sesion", "Sesion finalizada por el usuario")
    return {"status": "cerrado"}


@app.get("/api/auth/session")
def current_session(
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    user = validate_active_row(
        get_user_by_id(int(session["usuario_id"])),
        "Usuario",
    )
    roles = get_user_roles(int(session["usuario_id"]))
    return {
        "usuario_id": session["usuario_id"],
        "usuario_login": user.get("usuario_login"),
        "nombre": session["nombre"],
        "correo": session["correo"],
        "must_change_password": bool(user.get("must_change_password")),
        "cargo": user.get("cargo") or "",
        "roles": [role["nombre"] for role in roles],
        "inicio": session["inicio"],
        "auth_transport": session["auth_transport"],
    }


@app.post("/api/auth/change-password")
def change_own_password(
    payload: ChangePasswordPayload,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    user = validate_active_row(
        get_user_by_id(int(session["usuario_id"])),
        "Usuario",
    )
    current_hash = str(user.get("password_hash") or "")
    forced_change = bool(user.get("must_change_password"))
    if not forced_change:
        current_password = payload.password_actual or ""
        if not current_password or not verify_password(current_password, current_hash):
            raise HTTPException(
                status_code=400,
                detail="La contrasena actual no es correcta.",
            )
    if verify_password(payload.password_nueva, current_hash):
        raise HTTPException(
            status_code=422,
            detail="La nueva contrasena debe ser diferente a la actual.",
        )
    execute(
        """
        UPDATE usuarios
        SET password_hash = ?, must_change_password = 0
        WHERE id = ?
        """,
        (hash_password(payload.password_nueva), int(user["id"])),
    )
    add_activity(
        int(user["id"]),
        "Cambio de contrasena",
        "Contrasena actualizada por el usuario",
    )
    return {
        "status": "actualizada",
        "must_change_password": False,
    }


@app.post("/api/auth/credential-code")
def redeem_credential_code(
    payload: CredentialCodeRedeemPayload,
    request: Request,
) -> dict[str, Any]:
    correo = payload.correo.strip().lower()
    rate_key = f"credential-code:{correo}:{request_client_ip(request)}"
    enforce_login_rate_limit(rate_key)
    if not is_valid_email(correo):
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Codigo invalido o expirado.")
    user_row = fetch_one(
        """
        SELECT id
        FROM usuarios
        WHERE lower(correo) = lower(?)
        LIMIT 1
        """,
        (correo,),
    )
    if user_row is None:
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Codigo invalido o expirado.")
    usuario_id = int(user_row["id"])
    user = get_user_by_id(usuario_id)
    if user is None or normalize_estado(user.get("estado")) != "ACTIVO":
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Codigo invalido o expirado.")
    code_hash = credential_code_hash(usuario_id, payload.codigo)
    code_row = fetch_one(
        """
        SELECT id, expira_en, usado_en
        FROM usuario_codigos_credencial
        WHERE usuario_id = ? AND codigo_hash = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (usuario_id, code_hash),
    )
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if (
        code_row is None
        or code_row.get("usado_en")
        or now >= parse_time_reference(str(code_row["expira_en"]))
    ):
        register_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Codigo invalido o expirado.")
    if verify_password(payload.password_nueva, str(user.get("password_hash") or "")):
        raise HTTPException(
            status_code=422,
            detail="La nueva contrasena debe ser diferente a la actual.",
        )
    clear_login_failures(rate_key)
    used_at = now.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
    execute_many(
        [
            (
                """
                UPDATE usuario_codigos_credencial
                SET usado_en = ?
                WHERE usuario_id = ? AND usado_en IS NULL
                """,
                (used_at, usuario_id),
            ),
            (
                """
                UPDATE usuarios
                SET password_hash = ?, must_change_password = 0
                WHERE id = ?
                """,
                (hash_password(payload.password_nueva), usuario_id),
            ),
        ]
    )
    close_existing_sessions(usuario_id)
    add_activity(
        usuario_id,
        "Cambio de credencial por codigo",
        "Contrasena actualizada con codigo enviado al correo",
        request_client_ip(request),
        "equipo-local",
    )
    return {"status": "actualizada"}


dashboard_read = require_permission("OP_DASH")
users_read = require_permission("OP_USERS")
users_write = require_permission("OP_USERS", write=True)
roles_read = require_permission("OP_ROLES")
roles_write = require_permission("OP_ROLES", write=True)
groups_read = require_permission("OP_GROUPS")
groups_write = require_permission("OP_GROUPS", write=True)
portals_read = require_permission("OP_PORTALS")
portals_write = require_permission("OP_PORTALS", write=True)
audit_read = require_permission("OP_AUDIT")
audit_write = require_permission("OP_AUDIT", write=True)
compras_read = require_permission("OP_COMPRAS_VER")
compras_write = require_permission("OP_COMPRAS_GESTION", write=True)


@app.get("/api/dashboard/resumen")
def get_dashboard_summary(
    session: dict[str, Any] = Depends(users_read),
) -> dict[str, int]:
    return dashboard_summary()


@app.get("/api/usuarios")
def get_users(
    session: dict[str, Any] = Depends(users_read),
) -> list[dict[str, Any]]:
    return list_users()


@app.get("/api/modulos-acceso")
def get_module_access_catalog(
    session: dict[str, Any] = Depends(users_read),
) -> list[dict[str, Any]]:
    return module_access_catalog()


@app.post("/api/usuarios")
def create_user(
    payload: UsuarioCreate,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, Any]:
    nombre = payload.nombre.strip()
    correo = payload.correo.strip().lower()
    usuario_login = normalize_username(payload.usuario_login)
    cargo = (payload.cargo or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_email(correo):
        raise HTTPException(status_code=422, detail="Correo invalido.")
    if not is_allowed_email_domain(correo):
        raise HTTPException(
            status_code=422,
            detail="El dominio del correo no esta autorizado.",
        )
    if unique_email_exists(correo):
        raise HTTPException(status_code=409, detail="El correo ya existe.")
    if usuario_login:
        if not is_valid_username(usuario_login):
            raise HTTPException(
                status_code=422,
                detail="El usuario debe tener entre 3 y 60 caracteres validos.",
            )
        if unique_username_exists(usuario_login):
            raise HTTPException(status_code=409, detail="El usuario ya existe.")
    else:
        usuario_login = derive_username(correo)
    password_hash = hash_password(payload.password_plain) if payload.password_plain else None
    usuario_id = execute(
        """
        INSERT INTO usuarios (
          usuario_login, nombre, correo, password_hash, must_change_password,
          cargo, estado, avatar_url, fecha_creacion, ultimo_acceso
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, NULL)
        """,
        (
            usuario_login,
            nombre,
            correo,
            password_hash,
            1 if payload.must_change_password else 0,
            cargo,
            estado,
            now_iso(),
        ),
    )
    if payload.modulos_permitidos is not None:
        apply_user_module_access(usuario_id, payload.modulos_permitidos)
    add_activity(
        session["usuario_id"],
        "Creacion de usuario",
        f"Se creo el usuario {usuario_login} ({correo})",
    )
    return build_user_row(validate_active_row(get_user_by_id(usuario_id), "Usuario"))


@app.put("/api/usuarios/{usuario_id}")
def update_user(
    usuario_id: int,
    payload: UsuarioUpdate,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, Any]:
    current = validate_active_row(get_user_by_id(usuario_id), "Usuario")
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    correo = payload.correo.strip().lower() if payload.correo is not None else current["correo"]
    usuario_login = (
        normalize_username(payload.usuario_login)
        if payload.usuario_login is not None
        else normalize_username(current.get("usuario_login"))
    )
    cargo = payload.cargo.strip() if payload.cargo is not None else current.get("cargo")
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_email(correo):
        raise HTTPException(status_code=422, detail="Correo invalido.")
    if not is_allowed_email_domain(correo):
        raise HTTPException(
            status_code=422,
            detail="El dominio del correo no esta autorizado.",
        )
    if unique_email_exists(correo, usuario_id):
        raise HTTPException(status_code=409, detail="El correo ya existe.")
    if usuario_login:
        if not is_valid_username(usuario_login):
            raise HTTPException(
                status_code=422,
                detail="El usuario debe tener entre 3 y 60 caracteres validos.",
            )
        if unique_username_exists(usuario_login, usuario_id):
            raise HTTPException(status_code=409, detail="El usuario ya existe.")
    else:
        usuario_login = derive_username(correo, usuario_id)
    password_hash = current.get("password_hash")
    must_change_password = int(current.get("must_change_password") or 0)
    if payload.must_change_password is not None:
        must_change_password = 1 if payload.must_change_password else 0
    if payload.password_plain:
        password_hash = hash_password(payload.password_plain)
        if payload.must_change_password is None:
            must_change_password = 0
    execute(
        """
        UPDATE usuarios
        SET usuario_login = ?, nombre = ?, correo = ?, password_hash = ?,
            must_change_password = ?, cargo = ?, estado = ?
        WHERE id = ?
        """,
        (
            usuario_login,
            nombre,
            correo,
            password_hash,
            must_change_password,
            cargo,
            estado,
            usuario_id,
        ),
    )
    if payload.modulos_permitidos is not None:
        apply_user_module_access(usuario_id, payload.modulos_permitidos)
    add_activity(
        session["usuario_id"], "Actualizacion de usuario", f"Usuario {usuario_id} actualizado"
    )
    return build_user_row(validate_active_row(get_user_by_id(usuario_id), "Usuario"))


@app.delete("/api/usuarios/{usuario_id}")
def delete_user(
    usuario_id: int,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
    add_activity(session["usuario_id"], "Eliminacion de usuario", f"Usuario {usuario_id} eliminado")
    return {"status": "eliminado"}


@app.post("/api/usuarios/{usuario_id}/credencial/codigo")
def send_user_credential_code(
    usuario_id: int,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, Any]:
    user = validate_active_row(get_user_by_id(usuario_id), "Usuario")
    if normalize_estado(user.get("estado")) != "ACTIVO":
        raise HTTPException(
            status_code=409,
            detail="No se puede enviar codigo a un usuario inactivo.",
        )
    correo = str(user.get("correo") or "").strip().lower()
    if not is_valid_email(correo):
        raise HTTPException(status_code=422, detail="El correo del usuario no es valido.")
    now = datetime.now(timezone.utc).replace(microsecond=0)
    expires = now + timedelta(minutes=15)
    code = f"{secrets.randbelow(1_000_000):06d}"
    code_hash = credential_code_hash(usuario_id, code)
    now_text = now.isoformat().replace("+00:00", "Z")
    expires_text = expires.isoformat().replace("+00:00", "Z")
    execute(
        """
        UPDATE usuario_codigos_credencial
        SET usado_en = ?
        WHERE usuario_id = ? AND usado_en IS NULL
        """,
        (now_text, usuario_id),
    )
    execute(
        """
        INSERT INTO usuario_codigos_credencial (
          usuario_id, codigo_hash, expira_en, usado_en, creado_en
        )
        VALUES (?, ?, ?, NULL, ?)
        """,
        (usuario_id, code_hash, expires_text, now_text),
    )
    try:
        send_credential_code_email(user, code)
    except Exception as exc:
        execute(
            "DELETE FROM usuario_codigos_credencial WHERE codigo_hash = ?",
            (code_hash,),
        )
        add_activity(
            int(session["usuario_id"]),
            "Error al enviar codigo de credencial",
            f"No se pudo enviar el correo al usuario {usuario_id}",
        )
        raise HTTPException(
            status_code=502,
            detail="No se pudo enviar el correo con el codigo de verificacion.",
        ) from exc
    add_activity(
        int(session["usuario_id"]),
        "Codigo de credencial enviado",
        f"Se envio un codigo de verificacion a {correo}",
    )
    return {
        "enviado": True,
        "correo": correo,
        "expira_minutos": 15,
    }


@app.get("/api/usuarios/{usuario_id}/asignaciones")
def get_user_assignments(
    usuario_id: int,
    session: dict[str, Any] = Depends(users_read),
) -> dict[str, Any]:
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    return {
        "usuario_id": usuario_id,
        "roles": get_user_roles(usuario_id),
        "grupos": get_user_groups(usuario_id),
    }


@app.get("/api/usuarios/{usuario_id}/accesos-externos")
def get_user_external_accesses(
    usuario_id: int,
    session: dict[str, Any] = Depends(users_read),
) -> list[dict[str, Any]]:
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    return get_external_accesses(usuario_id)


@app.put("/api/usuarios/{usuario_id}/accesos-externos/{sistema}")
def set_user_external_access(
    usuario_id: int,
    sistema: str,
    payload: ExternalAccessPayload,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, Any]:
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    system_code = sistema.strip().upper()
    if system_code not in EXTERNAL_PORTAL_DEFAULTS:
        raise HTTPException(
            status_code=404,
            detail="Portal externo no soportado.",
        )
    current = fetch_one(
        """
        SELECT clave_cifrada, url_acceso, ejecutable, wcf, basedir, compania, modo_completo
        FROM usuario_accesos_externos
        WHERE usuario_id = ? AND sistema = ?
        LIMIT 1
        """,
        (usuario_id, system_code),
    )
    encrypted_password = current.get("clave_cifrada") if current else None
    supplied_password = (payload.clave_externa or "").strip()
    if supplied_password:
        encrypted_password = encrypt_external_password(supplied_password)
    url_access = (payload.url_acceso or "").strip() or (
        current.get("url_acceso")
        if current and current.get("url_acceso")
        else EXTERNAL_PORTAL_DEFAULTS[system_code]["url"]
    )
    if not is_safe_destination_url(url_access):
        raise HTTPException(
            status_code=422,
            detail="URL de portal externo no permitida.",
        )
    defaults = EXTERNAL_PORTAL_DEFAULTS[system_code]

    def pick_launch_value(field: str, default_value: Any) -> str:
        supplied = getattr(payload, field)
        if supplied is not None:
            return str(supplied).strip()
        if current and current.get(field) is not None:
            return str(current.get(field)).strip()
        return str(default_value or "").strip()

    ejecutable = pick_launch_value("ejecutable", defaults.get("ejecutable", ""))
    wcf = pick_launch_value("wcf", defaults.get("wcf", ""))
    basedir = pick_launch_value("basedir", defaults.get("basedir", ""))
    compania = pick_launch_value("compania", defaults.get("compania", ""))
    if payload.modo_completo is not None:
        modo_completo = 1 if payload.modo_completo else 0
    elif current and current.get("modo_completo") is not None:
        modo_completo = 1 if current.get("modo_completo") else 0
    else:
        modo_completo = 1 if defaults.get("modo_completo") else 0
    if system_code == "SYSPRO":
        if not is_safe_windows_executable(ejecutable):
            raise HTTPException(
                status_code=422,
                detail="El ejecutable de SYSPRO no tiene una ruta valida.",
            )
        if not is_safe_wcf_server(wcf):
            raise HTTPException(
                status_code=422,
                detail="El servidor WCF de SYSPRO debe usar formato host:puerto.",
            )
        if not is_safe_launch_token_value(basedir):
            raise HTTPException(status_code=422, detail="BASEDIR de SYSPRO invalido.")
        if not is_safe_launch_token_value(compania):
            raise HTTPException(status_code=422, detail="Compania de SYSPRO invalida.")
    else:
        ejecutable = ""
        wcf = ""
        basedir = ""
        compania = ""
        modo_completo = 0
    execute(
        """
        INSERT INTO usuario_accesos_externos (
          usuario_id, sistema, usuario_externo, clave_cifrada, perfil,
          url_acceso, notas, ejecutable, wcf, basedir, compania,
          modo_completo, estado, actualizado_en
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(usuario_id, sistema) DO UPDATE SET
          usuario_externo = excluded.usuario_externo,
          clave_cifrada = excluded.clave_cifrada,
          perfil = excluded.perfil,
          url_acceso = excluded.url_acceso,
          notas = excluded.notas,
          ejecutable = excluded.ejecutable,
          wcf = excluded.wcf,
          basedir = excluded.basedir,
          compania = excluded.compania,
          modo_completo = excluded.modo_completo,
          estado = excluded.estado,
          actualizado_en = excluded.actualizado_en
        """,
        (
            usuario_id,
            system_code,
            (payload.usuario_externo or "").strip() or None,
            encrypted_password,
            (payload.perfil or "").strip() or None,
            url_access,
            (payload.notas or "").strip() or None,
            ejecutable or None,
            wcf or None,
            basedir or None,
            compania or None,
            modo_completo,
            normalize_estado(payload.estado),
            now_iso(),
        ),
    )
    add_activity(
        int(session["usuario_id"]),
        "Actualizacion de acceso externo",
        f"Usuario {usuario_id}, sistema {system_code}",
    )
    return next(
        access for access in get_external_accesses(usuario_id) if access["sistema"] == system_code
    )


@app.post("/api/usuarios/{usuario_id}/accesos-externos/{sistema}/clave")
def reveal_user_external_password(
    usuario_id: int,
    sistema: str,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    system_code = sistema.strip().upper()
    row = fetch_one(
        """
        SELECT clave_cifrada
        FROM usuario_accesos_externos
        WHERE usuario_id = ? AND sistema = ?
        LIMIT 1
        """,
        (usuario_id, system_code),
    )
    if row is None or not row.get("clave_cifrada"):
        raise HTTPException(
            status_code=404,
            detail="El usuario no tiene contraseña externa configurada.",
        )
    password = decrypt_external_password(str(row["clave_cifrada"]))
    if password is None:
        raise HTTPException(
            status_code=500,
            detail="No se pudo descifrar la credencial externa.",
        )
    add_activity(
        int(session["usuario_id"]),
        "Consulta de credencial externa",
        f"Usuario {usuario_id}, sistema {system_code}",
    )
    return {"sistema": system_code, "clave_externa": password}


@app.post("/api/usuarios/{usuario_id}/roles")
def assign_role(
    usuario_id: int,
    payload: AssignmentPayload,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    if payload.rol_id is None:
        raise HTTPException(status_code=422, detail="rol_id requerido.")
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    validate_active_row(get_role_by_id(payload.rol_id), "Rol")
    execute(
        "INSERT OR IGNORE INTO usuarios_roles (usuario_id, rol_id) VALUES (?, ?)",
        (usuario_id, payload.rol_id),
    )
    add_activity(
        session["usuario_id"],
        "Asignacion de rol",
        f"Rol {payload.rol_id} asignado al usuario {usuario_id}",
    )
    return {"status": "asignado"}


@app.delete("/api/usuarios/{usuario_id}/roles/{rol_id}")
def remove_role(
    usuario_id: int,
    rol_id: int,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    execute("DELETE FROM usuarios_roles WHERE usuario_id = ? AND rol_id = ?", (usuario_id, rol_id))
    add_activity(
        session["usuario_id"],
        "Desasignacion de rol",
        f"Rol {rol_id} retirado del usuario {usuario_id}",
    )
    return {"status": "retirado"}


@app.post("/api/usuarios/{usuario_id}/grupos")
def assign_group(
    usuario_id: int,
    payload: AssignmentPayload,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    if payload.grupo_id is None:
        raise HTTPException(status_code=422, detail="grupo_id requerido.")
    validate_active_row(get_user_by_id(usuario_id), "Usuario")
    validate_active_row(get_group_by_id(payload.grupo_id), "Grupo")
    execute(
        "INSERT OR IGNORE INTO usuarios_grupos (usuario_id, grupo_id) VALUES (?, ?)",
        (usuario_id, payload.grupo_id),
    )
    add_activity(
        session["usuario_id"],
        "Asignacion de grupo",
        f"Grupo {payload.grupo_id} asignado al usuario {usuario_id}",
    )
    return {"status": "asignado"}


@app.delete("/api/usuarios/{usuario_id}/grupos/{grupo_id}")
def remove_group(
    usuario_id: int,
    grupo_id: int,
    session: dict[str, Any] = Depends(users_write),
) -> dict[str, str]:
    execute(
        "DELETE FROM usuarios_grupos WHERE usuario_id = ? AND grupo_id = ?", (usuario_id, grupo_id)
    )
    add_activity(
        session["usuario_id"],
        "Desasignacion de grupo",
        f"Grupo {grupo_id} retirado del usuario {usuario_id}",
    )
    return {"status": "retirado"}


@app.get("/api/roles")
def get_roles(
    session: dict[str, Any] = Depends(roles_read),
) -> list[dict[str, Any]]:
    return list_roles()


@app.post("/api/roles")
def create_role(
    payload: RolePayload,
    session: dict[str, Any] = Depends(roles_write),
) -> dict[str, Any]:
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    descripcion = (payload.descripcion or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de rol invalido.")
    if fetch_one("SELECT 1 FROM roles WHERE codigo = ? LIMIT 1", (codigo,)) is not None:
        raise HTTPException(status_code=409, detail="El codigo de rol ya existe.")
    rol_id = execute(
        "INSERT INTO roles (codigo, nombre, descripcion, estado) VALUES (?, ?, ?, ?)",
        (codigo, nombre, descripcion, estado),
    )
    add_activity(session["usuario_id"], "Creacion de rol", f"Rol {codigo} creado")
    return validate_active_row(get_role_by_id(rol_id), "Rol")


@app.put("/api/roles/{rol_id}")
def update_role(
    rol_id: int,
    payload: RoleUpdatePayload,
    session: dict[str, Any] = Depends(roles_write),
) -> dict[str, Any]:
    current = validate_active_row(get_role_by_id(rol_id), "Rol")
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    descripcion = (
        payload.descripcion.strip()
        if payload.descripcion is not None
        else current.get("descripcion")
    )
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de rol invalido.")
    if (
        fetch_one("SELECT 1 FROM roles WHERE codigo = ? AND id <> ? LIMIT 1", (codigo, rol_id))
        is not None
    ):
        raise HTTPException(status_code=409, detail="El codigo de rol ya existe.")
    execute(
        "UPDATE roles SET codigo = ?, nombre = ?, descripcion = ?, estado = ? WHERE id = ?",
        (codigo, nombre, descripcion, estado, rol_id),
    )
    add_activity(session["usuario_id"], "Actualizacion de rol", f"Rol {rol_id} actualizado")
    return validate_active_row(get_role_by_id(rol_id), "Rol")


@app.delete("/api/roles/{rol_id}")
def delete_role(
    rol_id: int,
    session: dict[str, Any] = Depends(roles_write),
) -> dict[str, str]:
    validate_active_row(get_role_by_id(rol_id), "Rol")
    execute("DELETE FROM roles WHERE id = ?", (rol_id,))
    add_activity(session["usuario_id"], "Eliminacion de rol", f"Rol {rol_id} eliminado")
    return {"status": "eliminado"}


@app.get("/api/grupos")
def get_groups(
    session: dict[str, Any] = Depends(groups_read),
) -> list[dict[str, Any]]:
    return list_groups()


@app.post("/api/grupos")
def create_group(
    payload: GroupPayload,
    session: dict[str, Any] = Depends(groups_write),
) -> dict[str, Any]:
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    descripcion = (payload.descripcion or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de grupo invalido.")
    if fetch_one("SELECT 1 FROM grupos WHERE codigo = ? LIMIT 1", (codigo,)) is not None:
        raise HTTPException(status_code=409, detail="El codigo de grupo ya existe.")
    grupo_id = execute(
        "INSERT INTO grupos (codigo, nombre, descripcion, estado) VALUES (?, ?, ?, ?)",
        (codigo, nombre, descripcion, estado),
    )
    add_activity(session["usuario_id"], "Creacion de grupo", f"Grupo {codigo} creado")
    return validate_active_row(get_group_by_id(grupo_id), "Grupo")


@app.put("/api/grupos/{grupo_id}")
def update_group(
    grupo_id: int,
    payload: GroupUpdatePayload,
    session: dict[str, Any] = Depends(groups_write),
) -> dict[str, Any]:
    current = validate_active_row(get_group_by_id(grupo_id), "Grupo")
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    descripcion = (
        payload.descripcion.strip()
        if payload.descripcion is not None
        else current.get("descripcion")
    )
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de grupo invalido.")
    if (
        fetch_one("SELECT 1 FROM grupos WHERE codigo = ? AND id <> ? LIMIT 1", (codigo, grupo_id))
        is not None
    ):
        raise HTTPException(status_code=409, detail="El codigo de grupo ya existe.")
    execute(
        "UPDATE grupos SET codigo = ?, nombre = ?, descripcion = ?, estado = ? WHERE id = ?",
        (codigo, nombre, descripcion, estado, grupo_id),
    )
    add_activity(session["usuario_id"], "Actualizacion de grupo", f"Grupo {grupo_id} actualizado")
    return validate_active_row(get_group_by_id(grupo_id), "Grupo")


@app.delete("/api/grupos/{grupo_id}")
def delete_group(
    grupo_id: int,
    session: dict[str, Any] = Depends(groups_write),
) -> dict[str, str]:
    validate_active_row(get_group_by_id(grupo_id), "Grupo")
    execute("DELETE FROM grupos WHERE id = ?", (grupo_id,))
    add_activity(session["usuario_id"], "Eliminacion de grupo", f"Grupo {grupo_id} eliminado")
    return {"status": "eliminado"}


@app.get("/api/menus")
def get_menus(
    session: dict[str, Any] = Depends(portals_read),
) -> list[dict[str, Any]]:
    return list_menus()


@app.get("/api/menus/arbol")
def get_menu_tree(
    session: dict[str, Any] = Depends(portals_read),
) -> list[dict[str, object]]:
    return list_menu_tree()


@app.post("/api/menus")
def create_menu(
    payload: MenuPayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de menu invalido.")
    if not is_safe_destination_url(payload.url):
        raise HTTPException(status_code=422, detail="URL de menu no permitida.")
    if fetch_one("SELECT 1 FROM menus WHERE codigo = ? LIMIT 1", (codigo,)) is not None:
        raise HTTPException(status_code=409, detail="El codigo de menu ya existe.")
    menu_id = execute(
        """
        INSERT INTO menus (
          portal_id, modulo_id, menu_padre_id, codigo, nombre, icono, orden,
          url, componente, abre_nueva_pestana, requiere_log, estado
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.portal_id,
            payload.modulo_id,
            payload.menu_padre_id,
            codigo,
            nombre,
            payload.icono,
            payload.orden,
            (payload.url or "").strip() or None,
            (payload.componente or "").strip() or None,
            int(payload.abre_nueva_pestana),
            int(payload.requiere_log),
            estado,
        ),
    )
    add_activity(session["usuario_id"], "Creacion de menu", f"Menu {codigo} creado")
    return validate_active_row(get_menu_by_id(menu_id), "Menu")


@app.put("/api/menus/{menu_id}")
def update_menu(
    menu_id: int,
    payload: MenuPayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    current = validate_active_row(get_menu_by_id(menu_id), "Menu")
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de menu invalido.")
    if not is_safe_destination_url(payload.url):
        raise HTTPException(status_code=422, detail="URL de menu no permitida.")
    if (
        fetch_one("SELECT 1 FROM menus WHERE codigo = ? AND id <> ? LIMIT 1", (codigo, menu_id))
        is not None
    ):
        raise HTTPException(status_code=409, detail="El codigo de menu ya existe.")
    execute(
        """
        UPDATE menus
        SET portal_id = ?, modulo_id = ?, menu_padre_id = ?, codigo = ?, nombre = ?,
            icono = ?, orden = ?, url = ?, componente = ?, abre_nueva_pestana = ?,
            requiere_log = ?, estado = ?
        WHERE id = ?
        """,
        (
            payload.portal_id,
            payload.modulo_id,
            payload.menu_padre_id,
            codigo,
            nombre,
            payload.icono,
            payload.orden,
            (payload.url or "").strip() or None,
            (payload.componente or "").strip() or None,
            int(payload.abre_nueva_pestana),
            int(payload.requiere_log),
            estado,
            menu_id,
        ),
    )
    add_activity(session["usuario_id"], "Actualizacion de menu", f"Menu {menu_id} actualizado")
    return validate_active_row(get_menu_by_id(menu_id), "Menu")


@app.delete("/api/menus/{menu_id}")
def delete_menu(
    menu_id: int,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, str]:
    validate_active_row(get_menu_by_id(menu_id), "Menu")
    execute("DELETE FROM menus WHERE id = ?", (menu_id,))
    add_activity(session["usuario_id"], "Eliminacion de menu", f"Menu {menu_id} eliminado")
    return {"status": "eliminado"}


@app.get("/api/modulos")
def get_modules(
    session: dict[str, Any] = Depends(portals_read),
) -> list[dict[str, Any]]:
    return list_modules()


@app.post("/api/modulos")
def create_module(
    payload: ModulePayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    portal = validate_active_row(
        fetch_one("SELECT id, nombre FROM portales WHERE id = ?", (payload.portal_id,)), "Portal"
    )
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    descripcion = (payload.descripcion or "").strip() or None
    icono = (payload.icono or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de modulo invalido.")
    if fetch_one("SELECT 1 FROM modulos WHERE codigo = ? LIMIT 1", (codigo,)) is not None:
        raise HTTPException(status_code=409, detail="El codigo de modulo ya existe.")
    modulo_id = execute(
        "INSERT INTO modulos (portal_id, codigo, nombre, descripcion, icono, estado) VALUES (?, ?, ?, ?, ?, ?)",
        (portal["id"], codigo, nombre, descripcion, icono, estado),
    )
    add_activity(session["usuario_id"], "Creacion de modulo", f"Modulo {codigo} creado")
    return validate_active_row(get_module_by_id(modulo_id), "Modulo")


@app.put("/api/modulos/{modulo_id}")
def update_module(
    modulo_id: int,
    payload: ModuleUpdatePayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    current = validate_active_row(get_module_by_id(modulo_id), "Modulo")
    portal_id = payload.portal_id if payload.portal_id is not None else current["portal_id"]
    portal = validate_active_row(
        fetch_one("SELECT id, nombre FROM portales WHERE id = ?", (portal_id,)), "Portal"
    )
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    descripcion = (
        payload.descripcion.strip()
        if payload.descripcion is not None
        else current.get("descripcion")
    )
    icono = payload.icono.strip() if payload.icono is not None else current.get("icono")
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de modulo invalido.")
    if (
        fetch_one("SELECT 1 FROM modulos WHERE codigo = ? AND id <> ? LIMIT 1", (codigo, modulo_id))
        is not None
    ):
        raise HTTPException(status_code=409, detail="El codigo de modulo ya existe.")
    execute(
        "UPDATE modulos SET portal_id = ?, codigo = ?, nombre = ?, descripcion = ?, icono = ?, estado = ? WHERE id = ?",
        (portal["id"], codigo, nombre, descripcion, icono, estado, modulo_id),
    )
    add_activity(
        session["usuario_id"], "Actualizacion de modulo", f"Modulo {modulo_id} actualizado"
    )
    return validate_active_row(get_module_by_id(modulo_id), "Modulo")


@app.delete("/api/modulos/{modulo_id}")
def delete_module(
    modulo_id: int,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, str]:
    validate_active_row(get_module_by_id(modulo_id), "Modulo")
    execute("DELETE FROM modulos WHERE id = ?", (modulo_id,))
    add_activity(session["usuario_id"], "Eliminacion de modulo", f"Modulo {modulo_id} eliminado")
    return {"status": "eliminado"}


@app.get("/api/opciones")
def get_options(
    session: dict[str, Any] = Depends(portals_read),
) -> list[dict[str, Any]]:
    return list_options()


@app.post("/api/opciones")
def create_option(
    payload: OptionPayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    validate_active_row(get_menu_by_id(payload.menu_id), "Menu")
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    tipo = payload.tipo.strip().upper()
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de opcion invalido.")
    if not is_safe_destination_url(payload.url):
        raise HTTPException(status_code=422, detail="URL de opcion no permitida.")
    if fetch_one("SELECT 1 FROM opciones_programa WHERE codigo = ? LIMIT 1", (codigo,)) is not None:
        raise HTTPException(status_code=409, detail="El codigo de opcion ya existe.")
    option_id = execute(
        """
        INSERT INTO opciones_programa (
          menu_id, codigo, nombre, tipo, url, componente, abre_nueva_pestana, requiere_log, estado
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.menu_id,
            codigo,
            nombre,
            tipo,
            (payload.url or "").strip() or None,
            (payload.componente or "").strip() or None,
            1 if payload.abre_nueva_pestana else 0,
            1 if payload.requiere_log else 0,
            estado,
        ),
    )
    add_activity(session["usuario_id"], "Creacion de opcion", f"Opcion {codigo} creada")
    return validate_active_row(get_option_by_id(option_id), "Opcion")


@app.put("/api/opciones/{opcion_id}")
def update_option(
    opcion_id: int,
    payload: OptionUpdatePayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    current = validate_active_row(get_option_by_id(opcion_id), "Opcion")
    menu_id = payload.menu_id if payload.menu_id is not None else current["menu_id"]
    validate_active_row(get_menu_by_id(int(menu_id)), "Menu")
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    tipo = payload.tipo.strip().upper() if payload.tipo is not None else current["tipo"]
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de opcion invalido.")
    if not is_safe_destination_url(payload.url):
        raise HTTPException(status_code=422, detail="URL de opcion no permitida.")
    if (
        fetch_one(
            "SELECT 1 FROM opciones_programa WHERE codigo = ? AND id <> ? LIMIT 1",
            (codigo, opcion_id),
        )
        is not None
    ):
        raise HTTPException(status_code=409, detail="El codigo de opcion ya existe.")
    execute(
        """
        UPDATE opciones_programa
        SET menu_id = ?, codigo = ?, nombre = ?, tipo = ?, url = ?, componente = ?,
            abre_nueva_pestana = ?, requiere_log = ?, estado = ?
        WHERE id = ?
        """,
        (
            menu_id,
            codigo,
            nombre,
            tipo,
            (payload.url.strip() if payload.url is not None else current.get("url")),
            (
                payload.componente.strip()
                if payload.componente is not None
                else current.get("componente")
            ),
            (
                int(payload.abre_nueva_pestana)
                if payload.abre_nueva_pestana is not None
                else int(current.get("abre_nueva_pestana") or 0)
            ),
            (
                int(payload.requiere_log)
                if payload.requiere_log is not None
                else int(current.get("requiere_log") or 1)
            ),
            estado,
            opcion_id,
        ),
    )
    add_activity(
        session["usuario_id"], "Actualizacion de opcion", f"Opcion {opcion_id} actualizada"
    )
    return validate_active_row(get_option_by_id(opcion_id), "Opcion")


@app.delete("/api/opciones/{opcion_id}")
def delete_option(
    opcion_id: int,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, str]:
    validate_active_row(get_option_by_id(opcion_id), "Opcion")
    execute("DELETE FROM opciones_programa WHERE id = ?", (opcion_id,))
    add_activity(session["usuario_id"], "Eliminacion de opcion", f"Opcion {opcion_id} eliminada")
    return {"status": "eliminado"}


@app.get("/api/sesiones")
def get_sessions(
    session: dict[str, Any] = Depends(audit_read),
) -> list[dict[str, Any]]:
    return list_sessions()


@app.get("/api/sesiones/activas")
def get_active_sessions(
    session: dict[str, Any] = Depends(audit_read),
) -> list[dict[str, Any]]:
    return [
        row for row in list_sessions() if normalize_estado(row.get("estado"), "ACTIVA") == "ACTIVA"
    ]


@app.post("/api/sesiones/{sesion_id}/cerrar")
def close_session(
    sesion_id: int,
    response: Response,
    session: dict[str, Any] = Depends(audit_write),
) -> dict[str, str]:
    target = validate_active_row(
        fetch_one("SELECT id, token FROM sesiones WHERE id = ?", (sesion_id,)), "Sesion"
    )
    token = str(target.get("token") or "").strip()
    execute(
        """
        UPDATE sesiones
        SET fin = ?, estado = 'CERRADA'
        WHERE id = ? AND estado = 'ACTIVA'
        """,
        (now_iso(), sesion_id),
    )
    if token and token == session.get("token"):
        clear_session_cookies(response)
    add_activity(session["usuario_id"], "Cierre de sesion", f"Sesion {sesion_id} cerrada")
    return {"status": "cerrado"}


def get_portal_by_id(portal_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT id, codigo, nombre, tipo, url_base, estado
        FROM portales
        WHERE id = ?
        """,
        (portal_id,),
    )


def public_user(row: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in row.items() if key != "password_hash"}


def credentials_fernet() -> Fernet:
    key_value = SETTINGS.credentials_key.strip()
    if key_value:
        key_bytes = key_value.encode("ascii")
    else:
        key_path = DB_PATH.parent / ".external_credentials.key"
        with CREDENTIALS_KEY_LOCK:
            if not key_path.exists():
                key_path.parent.mkdir(parents=True, exist_ok=True)
                key_path.write_bytes(Fernet.generate_key())
                try:
                    key_path.chmod(0o600)
                except OSError:
                    pass
            key_bytes = key_path.read_bytes().strip()
    try:
        return Fernet(key_bytes)
    except (ValueError, TypeError) as exc:
        raise RuntimeError("PORTAL_CREDENTIALS_KEY no es una clave Fernet valida.") from exc


def encrypt_external_password(password: str) -> str:
    return credentials_fernet().encrypt(password.encode("utf-8")).decode("ascii")


def decrypt_external_password(encrypted: str | None) -> str | None:
    if not encrypted:
        return None
    try:
        return credentials_fernet().decrypt(encrypted.encode("ascii")).decode("utf-8")
    except InvalidToken:
        return None


WINDOWS_EXECUTABLE_PATTERN = re.compile(
    r"^[A-Za-z]:(?:\\[^\\/:*?\"<>|\r\n]+)*\\[^\\/:*?\"<>|\r\n]+\.exe$",
    re.IGNORECASE,
)
WCF_SERVER_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+:\d{2,5}$")
LAUNCH_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,32}$")


def is_safe_windows_executable(value: str) -> bool:
    return bool(value and len(value) <= 260 and WINDOWS_EXECUTABLE_PATTERN.fullmatch(value))


def is_safe_wcf_server(value: str) -> bool:
    return bool(value and WCF_SERVER_PATTERN.fullmatch(value))


def is_safe_launch_token_value(value: str) -> bool:
    return bool(value and LAUNCH_TOKEN_PATTERN.fullmatch(value))


def get_external_access_row(usuario_id: int, system_code: str) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT sistema, usuario_externo, perfil, url_acceso, notas,
               ejecutable, wcf, basedir, compania, modo_completo,
               estado, actualizado_en, clave_cifrada
        FROM usuario_accesos_externos
        WHERE usuario_id = ? AND sistema = ?
        LIMIT 1
        """,
        (usuario_id, system_code.strip().upper()),
    )


def build_syspro_launch_descriptor(row: dict[str, Any]) -> dict[str, Any]:
    defaults = EXTERNAL_PORTAL_DEFAULTS["SYSPRO"]
    executable = str(row.get("ejecutable") or defaults["ejecutable"]).strip()
    wcf = str(row.get("wcf") or defaults["wcf"]).strip()
    basedir = str(
        row.get("basedir") if row.get("basedir") is not None else defaults["basedir"]
    ).strip()
    compania = str(
        row.get("compania") if row.get("compania") is not None else defaults["compania"]
    ).strip()
    modo_completo = (
        bool(row.get("modo_completo"))
        if row.get("modo_completo") is not None
        else bool(defaults.get("modo_completo", True))
    )
    operador = str(row.get("usuario_externo") or "").strip()
    password = decrypt_external_password(row.get("clave_cifrada")) or ""
    args: list[str] = []
    if wcf:
        args.append(f"/WCF={wcf}")
    if basedir:
        args.append(f"/BASEDIR={basedir}")
    if operador:
        args.append(f"/oper={operador}")
    if password:
        args.append(f"/pass={password}")
    if compania:
        args.append(f"/comp={compania}")
    if modo_completo:
        args.append("/F")
    command = subprocess.list2cmdline([executable, *args])
    return {
        "sistema": "SYSPRO",
        "modo": "comando",
        "ejecutable": executable,
        "argumentos": args,
        "comando": command,
    }


def build_external_access_descriptor(
    system_code: str,
    row: dict[str, Any],
) -> dict[str, Any]:
    normalized = system_code.strip().upper()
    if normalized == "SYSPRO":
        return build_syspro_launch_descriptor(row)
    url_access = row.get("url_acceso") or EXTERNAL_PORTAL_DEFAULTS[normalized]["url"]
    return {
        "sistema": normalized,
        "modo": "url",
        "url_acceso": url_access,
        "protocolo_url": url_access,
    }


def external_launch_token_hash(token: str) -> str:
    return hashlib.sha256(f"external-launch:{token}".encode("utf-8")).hexdigest()


def issue_external_launch_token(usuario_id: int, system_code: str) -> str:
    raw_token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    expires = now + timedelta(seconds=60)
    now_text = now.isoformat().replace("+00:00", "Z")
    expires_text = expires.isoformat().replace("+00:00", "Z")
    execute(
        "DELETE FROM external_launch_tickets WHERE expires_at < ?",
        (now_text,),
    )
    execute(
        """
        INSERT INTO external_launch_tickets (
          token_hash, usuario_id, sistema, expires_at, consumed_at, created_at
        )
        VALUES (?, ?, ?, ?, NULL, ?)
        """,
        (
            external_launch_token_hash(raw_token),
            usuario_id,
            system_code.strip().upper(),
            expires_text,
            now_text,
        ),
    )
    return raw_token


def get_external_accesses(usuario_id: int) -> list[dict[str, Any]]:
    rows = {
        str(row["sistema"]).upper(): row
        for row in fetch_all(
            """
            SELECT sistema, usuario_externo, perfil, url_acceso, notas,
                   ejecutable, wcf, basedir, compania, modo_completo,
                   estado, actualizado_en, clave_cifrada
            FROM usuario_accesos_externos
            WHERE usuario_id = ?
            """,
            (usuario_id,),
        )
    }
    result = []
    for system_code, defaults in EXTERNAL_PORTAL_DEFAULTS.items():
        row = rows.get(system_code)
        configured = bool(
            row
            and (
                row.get("usuario_externo")
                or row.get("clave_cifrada")
                or row.get("perfil")
                or row.get("notas")
            )
        )
        result.append(
            {
                "sistema": system_code,
                "nombre": defaults["nombre"],
                "usuario_externo": row.get("usuario_externo") if row else "",
                "perfil": row.get("perfil") if row else "",
                "url_acceso": (
                    row.get("url_acceso") if row and row.get("url_acceso") else defaults["url"]
                ),
                "notas": row.get("notas") if row else "",
                "ejecutable": (
                    row.get("ejecutable")
                    if row and row.get("ejecutable")
                    else defaults.get("ejecutable", "")
                ),
                "wcf": (
                    row.get("wcf")
                    if row and row.get("wcf")
                    else defaults.get("wcf", "")
                ),
                "basedir": (
                    row.get("basedir")
                    if row and row.get("basedir") is not None
                    else defaults.get("basedir", "")
                ),
                "compania": (
                    row.get("compania")
                    if row and row.get("compania") is not None
                    else defaults.get("compania", "")
                ),
                "modo_completo": (
                    bool(row.get("modo_completo"))
                    if row and row.get("modo_completo") is not None
                    else bool(defaults.get("modo_completo", False))
                ),
                "estado": row.get("estado") if row else "INACTIVO",
                "actualizado_en": row.get("actualizado_en") if row else None,
                "configurado": configured,
                "clave_configurada": bool(row and row.get("clave_cifrada")),
            }
        )
    return result


PERMISSION_TABLES = {
    "usuario": ("permisos_usuario", "usuario_id"),
    "rol": ("permisos_rol", "rol_id"),
    "grupo": ("permisos_grupo", "grupo_id"),
}


def validate_permission_principal(scope: str, principal_id: int) -> None:
    validators = {
        "usuario": get_user_by_id,
        "rol": get_role_by_id,
        "grupo": get_group_by_id,
    }
    validator = validators.get(scope)
    if validator is None:
        raise HTTPException(status_code=404, detail="Ambito de permiso no valido.")
    validate_active_row(validator(principal_id), scope.capitalize())


@app.get("/api/portales")
def get_portals(
    session: dict[str, Any] = Depends(portals_read),
) -> list[dict[str, Any]]:
    return list_portals()


@app.post("/api/portales")
def create_portal(
    payload: PortalPayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    tipo = payload.tipo.strip().upper()
    url_base = (payload.url_base or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de portal invalido.")
    if not is_safe_destination_url(url_base):
        raise HTTPException(status_code=422, detail="URL de portal no permitida.")
    if fetch_one("SELECT 1 FROM portales WHERE codigo = ? LIMIT 1", (codigo,)):
        raise HTTPException(status_code=409, detail="El codigo de portal ya existe.")
    portal_id = execute(
        """
        INSERT INTO portales (codigo, nombre, tipo, url_base, estado)
        VALUES (?, ?, ?, ?, ?)
        """,
        (codigo, nombre, tipo, url_base, estado),
    )
    add_activity(
        session["usuario_id"],
        "Creacion de portal",
        f"Portal {codigo} creado",
    )
    return validate_active_row(get_portal_by_id(portal_id), "Portal")


@app.put("/api/portales/{portal_id}")
def update_portal(
    portal_id: int,
    payload: PortalUpdatePayload,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, Any]:
    current = validate_active_row(get_portal_by_id(portal_id), "Portal")
    codigo = payload.codigo.strip().upper() if payload.codigo is not None else current["codigo"]
    nombre = payload.nombre.strip() if payload.nombre is not None else current["nombre"]
    tipo = payload.tipo.strip().upper() if payload.tipo is not None else current["tipo"]
    url_base = (
        (payload.url_base or "").strip() or None
        if payload.url_base is not None
        else current.get("url_base")
    )
    estado = (
        normalize_estado(payload.estado, current["estado"])
        if payload.estado is not None
        else current["estado"]
    )
    if not is_valid_code(codigo):
        raise HTTPException(status_code=422, detail="Codigo de portal invalido.")
    if not is_safe_destination_url(url_base):
        raise HTTPException(status_code=422, detail="URL de portal no permitida.")
    if fetch_one(
        "SELECT 1 FROM portales WHERE codigo = ? AND id <> ? LIMIT 1",
        (codigo, portal_id),
    ):
        raise HTTPException(status_code=409, detail="El codigo de portal ya existe.")
    execute(
        """
        UPDATE portales
        SET codigo = ?, nombre = ?, tipo = ?, url_base = ?, estado = ?
        WHERE id = ?
        """,
        (codigo, nombre, tipo, url_base, estado, portal_id),
    )
    add_activity(
        session["usuario_id"],
        "Actualizacion de portal",
        f"Portal {portal_id} actualizado",
    )
    return validate_active_row(get_portal_by_id(portal_id), "Portal")


@app.delete("/api/portales/{portal_id}")
def delete_portal(
    portal_id: int,
    session: dict[str, Any] = Depends(portals_write),
) -> dict[str, str]:
    validate_active_row(get_portal_by_id(portal_id), "Portal")
    if fetch_one("SELECT 1 FROM modulos WHERE portal_id = ? LIMIT 1", (portal_id,)):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un portal con modulos asociados.",
        )
    execute("DELETE FROM portales WHERE id = ?", (portal_id,))
    add_activity(
        session["usuario_id"],
        "Eliminacion de portal",
        f"Portal {portal_id} eliminado",
    )
    return {"status": "eliminado"}


@app.get("/api/permisos")
def get_permissions(
    session: dict[str, Any] = Depends(roles_read),
) -> dict[str, Any]:
    def rows(
        table: str,
        principal_column: str,
        principal_table: str,
    ) -> list[dict[str, Any]]:
        return fetch_all(f"""
            SELECT p.{principal_column} AS principal_id,
                   pr.nombre AS principal,
                   o.id AS opcion_id, o.codigo AS opcion_codigo,
                   o.nombre AS opcion, p.permiso
            FROM {table} p
            JOIN {principal_table} pr ON pr.id = p.{principal_column}
            JOIN opciones_programa o ON o.id = p.opcion_id
            ORDER BY principal_id, o.nombre
            """)

    return {
        "usuarios": rows("permisos_usuario", "usuario_id", "usuarios"),
        "roles": rows("permisos_rol", "rol_id", "roles"),
        "grupos": rows("permisos_grupo", "grupo_id", "grupos"),
    }


@app.get("/api/permisos/asignaciones")
def get_permission_assignments(
    session: dict[str, Any] = Depends(roles_read),
) -> dict[str, Any]:
    return get_permissions(session)


@app.put("/api/permisos/{scope}/{principal_id}/{opcion_id}")
def set_permission(
    scope: str,
    principal_id: int,
    opcion_id: int,
    payload: PermissionAssignmentPayload,
    session: dict[str, Any] = Depends(roles_write),
) -> dict[str, Any]:
    config = PERMISSION_TABLES.get(scope)
    if config is None:
        raise HTTPException(status_code=404, detail="Ambito de permiso no valido.")
    validate_permission_principal(scope, principal_id)
    validate_active_row(get_option_by_id(opcion_id), "Opcion")
    table, principal_column = config
    execute(
        f"""
        INSERT INTO {table} ({principal_column}, opcion_id, permiso)
        VALUES (?, ?, ?)
        ON CONFLICT({principal_column}, opcion_id)
        DO UPDATE SET permiso = excluded.permiso
        """,
        (principal_id, opcion_id, payload.permiso),
    )
    add_activity(
        session["usuario_id"],
        "Actualizacion de permiso",
        f"{scope} {principal_id}, opcion {opcion_id}: {payload.permiso}",
    )
    return {
        "status": "asignado",
        "scope": scope,
        "principal_id": principal_id,
        "opcion_id": opcion_id,
        "permiso": payload.permiso,
    }


@app.delete("/api/permisos/{scope}/{principal_id}/{opcion_id}")
def remove_permission(
    scope: str,
    principal_id: int,
    opcion_id: int,
    session: dict[str, Any] = Depends(roles_write),
) -> dict[str, str]:
    config = PERMISSION_TABLES.get(scope)
    if config is None:
        raise HTTPException(status_code=404, detail="Ambito de permiso no valido.")
    table, principal_column = config
    execute(
        f"DELETE FROM {table} WHERE {principal_column} = ? AND opcion_id = ?",
        (principal_id, opcion_id),
    )
    add_activity(
        session["usuario_id"],
        "Retiro de permiso",
        f"{scope} {principal_id}, opcion {opcion_id}",
    )
    return {"status": "retirado"}


@app.get("/api/permisos/matriz")
def get_permissions_matrix(
    rol_id: int | None = None,
    session: dict[str, Any] = Depends(roles_read),
) -> dict[str, Any]:
    roles = [role for role in list_roles() if normalize_estado(role.get("estado")) == "ACTIVO"]
    if rol_id is None:
        user_roles = get_user_roles(int(session["usuario_id"]))
        selected_role_id = (
            int(user_roles[0]["id"]) if user_roles else (int(roles[0]["id"]) if roles else None)
        )
    else:
        selected_role_id = rol_id
    headers = ["Opcion / Recurso"] + [role["nombre"] for role in roles]
    options = [
        option for option in list_options() if normalize_estado(option.get("estado")) == "ACTIVO"
    ]
    permission_rows = fetch_all("SELECT rol_id, opcion_id, permiso FROM permisos_rol")
    permission_map = {
        (int(row["rol_id"]), int(row["opcion_id"])): row["permiso"] for row in permission_rows
    }
    rows = []
    for option in options:
        rows.append(
            {
                "module": f"{option['portal']} / {option['nombre']}",
                "cells": [
                    permission_map.get(
                        (int(role["id"]), int(option["id"])),
                        DENIED,
                    )
                    for role in roles
                ],
            }
        )
    return {
        "headers": headers,
        "rows": rows,
        "rol_id": selected_role_id,
    }


@app.get("/api/logs/actividad")
def get_activity(
    limit: int = 20,
    session: dict[str, Any] = Depends(audit_read),
) -> list[dict[str, Any]]:
    return activity_rows(min(max(limit, 1), 200))


@app.get("/api/log-accesos")
def get_access_logs(
    limit: int = 25,
    session: dict[str, Any] = Depends(audit_read),
) -> list[dict[str, Any]]:
    return access_rows(min(max(limit, 1), 200))


@app.post("/api/log-accesos/inicio")
def register_access_start(
    payload: LogAccessPayload,
    request: Request,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    payload.usuario_id = int(session["usuario_id"])
    payload.ip = request_client_ip(request)
    payload.equipo = (payload.equipo or "equipo-local")[:120]
    payload.navegador = (request.headers.get("user-agent") or payload.navegador or "desconocido")[
        :120
    ]
    payload.hora_inicio = payload.hora_inicio or now_time()
    payload.estado = payload.estado or "EN_PROGRESO"
    log_id = add_access_log(payload)
    add_activity(
        payload.usuario_id,
        "Acceso a modulo",
        payload.programa_nombre or "Acceso registrado",
        payload.ip,
        payload.equipo,
    )
    return {"status": "registrado", "id": log_id}


@app.post("/api/log-accesos/fin")
def register_access_end(
    payload: LogAccessPayload,
    request: Request,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    payload.usuario_id = int(session["usuario_id"])
    payload.ip = request_client_ip(request)
    payload.equipo = (payload.equipo or "equipo-local")[:120]
    payload.navegador = (request.headers.get("user-agent") or payload.navegador or "desconocido")[
        :120
    ]
    payload.hora_fin = payload.hora_fin or now_time()
    estado = payload.estado or "EXITOSO"
    log_id = close_access_log(payload, estado)
    return {"status": "cerrado", "id": log_id}


@app.get("/api/portal/estado")
def portal_state(
    session: dict[str, Any] = Depends(dashboard_read),
) -> dict[str, Any]:
    return {
        "portal": "Plataforma Corporativa",
        "subportal": "Accesos Menues",
        "menus": len(list_menus()),
        "roles": len(list_roles()),
        "usuarios": len(list_users()),
        "modo_seguridad": SETTINGS.security_mode,
        "security_ai_configurado": SECURITY_AI.active,
    }


@app.get("/api/dw/access/status")
def access_dw_status(
    session: dict[str, Any] = Depends(dashboard_read),
) -> dict[str, Any]:
    ensure_access_dw_current()
    return {
        "mode": "materialized-cache",
        "source_version": ACCESS_CACHE_VERSION,
        "built_at": ACCESS_CACHE_BUILT_AT,
        "cached_users": len(ACCESS_CACHE_USERS),
        "cached_menus": len(ACCESS_CACHE_MENUS),
        "materialized_rows": sum(len(rows) for rows in ACCESS_CACHE_USERS.values()),
        "dw_ready": ACCESS_DW_PATH.exists(),
        "dw_bytes": ACCESS_DW_PATH.stat().st_size if ACCESS_DW_PATH.exists() else 0,
    }


@app.get("/api/portal/contexto")
def portal_context(
    response: Response,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    access_started = perf_counter()
    ensure_access_dw_current()
    user_id = int(session["usuario_id"])
    cached_user = ACCESS_CACHE_USER_META.get(user_id)
    user = validate_active_row(cached_user, "Usuario")
    roles = user["roles"]
    groups = user["grupos"]
    accessible_options = user_accessible_options(
        user_id,
        ensure_current=False,
    )
    portals = user_portals(user_id, ensure_current=False)
    security_status = SETTINGS.security_mode
    if SECURITY_AI.mode == "enforced":
        try:
            remote_context = SECURITY_AI.context({"id": user["id"], "correo": user["correo"]})
        except SecurityAIUnavailable as exc:
            raise HTTPException(
                status_code=503,
                detail="SECURITY-AI no esta disponible en modo enforced.",
            ) from exc
        remote_portals = remote_context.get("portales")
        if not isinstance(remote_portals, list):
            raise HTTPException(
                status_code=503,
                detail="SECURITY-AI devolvio un contexto sin portales.",
            )
        remote_codes = {
            str(item.get("codigo") or "").upper()
            for item in remote_portals
            if isinstance(item, dict) and item.get("autorizado") is True
        }
        portals = [portal for portal in portals if str(portal["codigo"]).upper() in remote_codes]
        security_status = "enforced"
    elif SECURITY_AI.mode == "shadow" and SECURITY_AI.active:
        try:
            SECURITY_AI.context({"id": user["id"], "correo": user["correo"]})
        except SecurityAIUnavailable:
            security_status = "shadow-unavailable"
    payload = {
        "usuario": {
            "id": user["id"],
            "usuario_login": user.get("usuario_login"),
            "nombre": user["nombre"],
            "correo": user["correo"],
            "cargo": user["cargo"],
            "estado": user["estado"],
        },
        "roles": roles,
        "grupos": groups,
        "version": app.version,
        "access_dw": {
            "mode": "materialized-cache",
            "source_version": ACCESS_CACHE_VERSION,
            "built_at": ACCESS_CACHE_BUILT_AT,
        },
        "portal_principal": "Plataforma Corporativa",
        "portales": portals,
        "accesos_externos": [
            access
            for access in get_external_accesses(user_id)
            if access["configurado"]
            and normalize_estado(access.get("estado"), "INACTIVO") == "ACTIVO"
        ],
        "menu_arbol": user_menu_tree(user_id, ensure_current=False),
        "permisos": {
            "opciones": [
                {
                    "codigo": option["codigo"],
                    "nombre": option["nombre"],
                    "permiso": option["permiso"],
                    "origen": option["origen"],
                    "portal": option["portal_codigo"],
                }
                for option in accessible_options
            ]
        },
        "modo_seguridad": security_status,
        "notificaciones": [
            {
                "titulo": "Sesion validada",
                "detalle": "El contexto fue resuelto con la sesion actual.",
                "nivel": "success",
            }
        ],
        "acciones_rapidas": [
            {
                "titulo": option["nombre"],
                "descripcion": option["portal_nombre"],
                "codigo": option["codigo"],
            }
            for option in accessible_options[:4]
        ],
    }
    response.headers["X-Access-Data-Source"] = "access-dw-cache"
    response.headers["Server-Timing"] = (
        f"access-context;dur={(perf_counter() - access_started) * 1000:.2f}"
    )
    return payload


@app.post("/api/portal/autorizar")
def authorize_portal_open(
    payload: PortalAuthorizationPayload,
    request: Request,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    user_id = int(session["usuario_id"])
    user = validate_active_row(get_user_by_id(user_id), "Usuario")
    portal_code = payload.portal_codigo.strip().upper()
    portal_row = validate_active_row(
        fetch_one(
            """
            SELECT id, codigo, nombre, tipo, url_base, estado
            FROM portales
            WHERE upper(codigo) = ? AND estado = 'ACTIVO'
            LIMIT 1
            """,
            (portal_code,),
        ),
        "Portal",
    )
    local_portals = {str(portal["codigo"]).upper(): portal for portal in user_portals(user_id)}
    local_portal = local_portals.get(portal_code)
    local_destination = str(local_portal.get("destino") or "").strip() if local_portal else ""
    local_allowed = bool(
        local_portal
        and payload.accion.strip().lower() == "abrir"
        and local_destination
        and is_safe_destination_url(local_destination)
    )
    reason = "authorized" if local_allowed else "local_policy_denied"
    allowed = local_allowed
    shadow_result: str | None = None
    if SECURITY_AI.mode == "shadow" and SECURITY_AI.active:
        try:
            remote = SECURITY_AI.authorize(
                portal_codigo=portal_code,
                recurso=payload.recurso or local_destination or str(portal_row["url_base"] or ""),
                accion=payload.accion,
                identity={"id": user["id"], "correo": user["correo"]},
            )
            shadow_result = "allow" if remote.allowed else "deny"
        except SecurityAIUnavailable as exc:
            shadow_result = f"error:{exc}"
    elif SECURITY_AI.mode == "enforced":
        if not SECURITY_AI.active:
            allowed = False
            reason = "security_ai_not_configured"
        else:
            try:
                remote = SECURITY_AI.authorize(
                    portal_codigo=portal_code,
                    recurso=payload.recurso
                    or local_destination
                    or str(portal_row["url_base"] or ""),
                    accion=payload.accion,
                    identity={"id": user["id"], "correo": user["correo"]},
                )
                destination_matches = remote.destination is None or remote.destination.rstrip(
                    "/"
                ) == local_destination.rstrip("/")
                allowed = local_allowed and remote.allowed and destination_matches
                reason = (
                    remote.reason
                    if allowed
                    else (
                        "destination_catalog_mismatch"
                        if remote.allowed and not destination_matches
                        else remote.reason
                    )
                )
            except SecurityAIUnavailable:
                allowed = False
                reason = "security_ai_unavailable"
    add_activity(
        user_id,
        "Autorizacion de portal",
        f"{portal_code}: {'PERMITIDO' if allowed else 'DENEGADO'} ({reason})",
        request_client_ip(request),
        "portal-corporativo",
    )
    add_access_log(
        LogAccessPayload(
            usuario_id=user_id,
            portal_id=int(portal_row["id"]),
            programa_nombre=str(portal_row["nombre"]),
            programa_url=local_destination or str(portal_row["url_base"] or ""),
            hora_inicio=now_time(),
            hora_fin=now_time(),
            duracion_segundos=0,
            estado="EXITOSO" if allowed else "DENEGADO",
            ip=request_client_ip(request),
            equipo="portal-corporativo",
            navegador="backend",
            mensaje_error=None if allowed else reason[:255],
        )
    )
    launch_url = None
    if allowed:
        launch_ticket = issue_launch_ticket(
            session_id=int(session["session_id"]),
            usuario_id=user_id,
            portal_codigo=portal_code,
            recurso=local_destination,
        )
        launch_url = append_launch_parameters(
            local_destination,
            launch_ticket,
        )
    return {
        "allow": allowed,
        "reason": reason,
        "destination": local_destination if allowed else None,
        "launch_url": launch_url,
        "ticket_expires_in": LAUNCH_TICKET_TTL_SECONDS if allowed else None,
        "return_to": "/portal-corporativo/",
        "portal_codigo": portal_code,
        "modo_seguridad": SETTINGS.security_mode,
        "shadow_result": shadow_result,
    }


@app.get("/portal/abrir/{portal_codigo}", include_in_schema=False)
def redirect_portal_open(
    portal_codigo: str,
    request: Request,
    session: dict[str, Any] = Depends(session_from_request),
) -> RedirectResponse:
    """Entrega el control al subportal sin depender de JavaScript."""
    decision = authorize_portal_open(
        PortalAuthorizationPayload(
            portal_codigo=portal_codigo,
            accion="abrir",
        ),
        request,
        session,
    )
    launch_url = str(decision.get("launch_url") or "").strip()
    if not decision.get("allow") or not launch_url:
        return RedirectResponse(
            url="/portal-corporativo/?portal_error=acceso_denegado",
            status_code=302,
        )
    return RedirectResponse(url=launch_url, status_code=302)


@app.post("/api/portal/launch/validate")
def validate_launch_ticket(payload: LaunchTicketPayload) -> dict[str, Any]:
    ticket_row = fetch_one(
        """
        SELECT id, sesion_id, usuario_id, portal_codigo, recurso,
               return_to, issued_at, expires_at, consumed_at
        FROM portal_launch_tickets
        WHERE ticket_hash = ?
        LIMIT 1
        """,
        (hash_launch_ticket(payload.ticket),),
    )
    if ticket_row is None or ticket_row.get("consumed_at"):
        raise HTTPException(
            status_code=401,
            detail="Credenciales de lanzamiento invalidas o ya utilizadas.",
        )
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if now >= parse_time_reference(str(ticket_row["expires_at"])):
        raise HTTPException(
            status_code=401,
            detail="Las credenciales de lanzamiento expiraron.",
        )
    session_row = fetch_one(
        """
        SELECT s.id, s.usuario_id, s.inicio, s.fin, s.estado,
               COALESCE(u.estado, 'INACTIVO') AS usuario_estado,
               COALESCE(u.must_change_password, 0) AS must_change_password
        FROM sesiones s
        LEFT JOIN usuarios u ON u.id = s.usuario_id
        WHERE s.id = ?
        LIMIT 1
        """,
        (int(ticket_row["sesion_id"]),),
    )
    if (
        session_row is None
        or normalize_estado(session_row.get("estado"), "CERRADA") != "ACTIVA"
        or is_session_expired(session_row)
        or normalize_estado(session_row.get("usuario_estado"), "INACTIVO") != "ACTIVO"
    ):
        raise HTTPException(
            status_code=401,
            detail="La sesion asociada ya no es valida.",
        )
    if session_row.get("must_change_password"):
        raise HTTPException(
            status_code=403,
            detail="Debes cambiar tu contrasena antes de continuar.",
        )
    consumed_at = now.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
    with database_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE portal_launch_tickets
            SET consumed_at = ?
            WHERE id = ? AND consumed_at IS NULL
            """,
            (consumed_at, int(ticket_row["id"])),
        )
        conn.commit()
        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=401,
                detail="Credenciales de lanzamiento ya utilizadas.",
            )
    usuario_id = int(ticket_row["usuario_id"])
    portal_codigo = str(ticket_row["portal_codigo"]).upper()
    ensure_access_dw_current()
    context = module_access_context(
        usuario_id,
        portal_codigo,
        ensure_current=False,
    )
    add_activity(
        usuario_id,
        "Ingreso a modulo",
        f"Acceso validado para {portal_codigo}",
    )
    context["validated_at"] = consumed_at
    context["credential_mode"] = "one_time_launch_ticket"
    if portal_codigo == "DOCUMENTOS_ELECTRONICOS":
        sso_token = issue_portal_sso_token(context, portal_codigo)
        if sso_token:
            context["portal_sso_token"] = sso_token
    return context


@app.get("/api/portal/modulo/{portal_codigo}")
def module_context(
    portal_codigo: str,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    ensure_access_dw_current()
    context = module_access_context(
        int(session["usuario_id"]),
        portal_codigo,
        ensure_current=False,
    )
    context["credential_mode"] = "portal_session"
    return context


def active_external_access_row(usuario_id: int, system_code: str) -> dict[str, Any]:
    normalized = system_code.strip().upper()
    if normalized not in EXTERNAL_PORTAL_DEFAULTS:
        raise HTTPException(status_code=404, detail="Aplicacion externa no soportada.")
    row = get_external_access_row(usuario_id, normalized)
    if row is None or normalize_estado(row.get("estado"), "INACTIVO") != "ACTIVO":
        raise HTTPException(
            status_code=403,
            detail="No tienes una aplicacion externa activa con ese codigo.",
        )
    if normalized == "SYSPRO" and (
        not str(row.get("usuario_externo") or "").strip()
        or not row.get("clave_cifrada")
    ):
        raise HTTPException(
            status_code=422,
            detail="Configura usuario y contrasena de SYSPRO antes de lanzarlo.",
        )
    return row


@app.post("/api/portal/accesos-externos/{sistema}/lanzar")
def launch_external_access(
    sistema: str,
    request: Request,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    user_id = int(session["usuario_id"])
    system_code = sistema.strip().upper()
    row = active_external_access_row(user_id, system_code)
    if system_code == "SYSPRO":
        token = issue_external_launch_token(user_id, system_code)
        request_origin = (request.headers.get("origin") or "").strip().rstrip("/")
        server_url = (
            request_origin
            if is_safe_destination_url(request_origin)
            else (SETTINGS.public_base_url or str(request.base_url).rstrip("/"))
        )
        descriptor = {
            "sistema": "SYSPRO",
            "modo": "protocolo",
            "protocolo_url": (
                "syspro://launch"
                f"?token={quote(token, safe='')}"
                f"&server={quote(server_url, safe='')}"
            ),
            "token_expira_en": 60,
            "url_acceso": row.get("url_acceso"),
        }
    else:
        descriptor = build_external_access_descriptor(system_code, row)
    add_activity(
        user_id,
        "Apertura de aplicacion externa",
        f"Solicitud de apertura para {system_code}",
        request_client_ip(request),
        "portal-corporativo",
    )
    return descriptor


@app.post("/api/portal/accesos-externos/{sistema}/comando")
def get_external_access_command(
    sistema: str,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    user_id = int(session["usuario_id"])
    system_code = sistema.strip().upper()
    row = active_external_access_row(user_id, system_code)
    descriptor = build_external_access_descriptor(system_code, row)
    add_activity(
        user_id,
        "Consulta de comando externo",
        f"Comando solicitado para {system_code}",
    )
    return descriptor


@app.post("/api/external-launch/redeem")
def redeem_external_launch(
    payload: ExternalLaunchRedeemPayload,
    request: Request,
) -> dict[str, Any]:
    token_hash = external_launch_token_hash(payload.token)
    ticket = fetch_one(
        """
        SELECT id, usuario_id, sistema, expires_at, consumed_at
        FROM external_launch_tickets
        WHERE token_hash = ?
        LIMIT 1
        """,
        (token_hash,),
    )
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if (
        ticket is None
        or ticket.get("consumed_at")
        or now >= parse_time_reference(str(ticket["expires_at"]))
    ):
        raise HTTPException(
            status_code=401,
            detail="Token de lanzamiento invalido o expirado.",
        )
    consumed_at = now.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
    with database_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE external_launch_tickets
            SET consumed_at = ?
            WHERE id = ? AND consumed_at IS NULL
            """,
            (consumed_at, int(ticket["id"])),
        )
        conn.commit()
        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=401,
                detail="Token de lanzamiento ya utilizado.",
            )
    user_id = int(ticket["usuario_id"])
    system_code = str(ticket["sistema"]).upper()
    user = get_user_by_id(user_id)
    if (
        user is None
        or normalize_estado(user.get("estado"), "INACTIVO") != "ACTIVO"
        or user.get("must_change_password")
    ):
        raise HTTPException(
            status_code=403,
            detail="La cuenta no puede lanzar aplicaciones externas en este momento.",
        )
    row = active_external_access_row(user_id, system_code)
    descriptor = build_external_access_descriptor(system_code, row)
    add_activity(
        user_id,
        "Apertura de aplicacion externa",
        f"Aplicacion {system_code} lanzada",
        request_client_ip(request),
        "external-launcher",
    )
    return descriptor


@app.get("/api/usuarios/{usuario_id}/contexto")
def user_context(
    usuario_id: int,
    session: dict[str, Any] = Depends(session_from_request),
) -> dict[str, Any]:
    ensure_password_current(session)
    if int(session["usuario_id"]) != usuario_id:
        permission, _ = effective_permission(
            int(session["usuario_id"]),
            "OP_USERS",
        )
        if permission == DENIED:
            raise HTTPException(
                status_code=403,
                detail="No tienes permiso para consultar otro usuario.",
            )
    user = validate_active_row(get_user_by_id(usuario_id), "Usuario")
    roles = get_user_roles(usuario_id)
    groups = get_user_groups(usuario_id)
    return {
        "usuario": public_user(user),
        "roles": roles,
        "grupos": groups,
        "portal_principal": pick_portal(roles),
    }


def get_supplier_by_id(supplier_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT id, codigo, nombre, ruc, estado, fecha_creacion
        FROM compras_proveedores
        WHERE id = ?
        """,
        (supplier_id,),
    )


def get_purchase_order_by_id(order_id: int) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT o.id, o.numero, o.proveedor_id, p.nombre AS proveedor,
               o.solicitante_id, u.nombre AS solicitante,
               o.fecha_emision, o.fecha_entrega, o.monto_total, o.moneda, o.estado
        FROM compras_ordenes o
        JOIN compras_proveedores p ON p.id = o.proveedor_id
        JOIN usuarios u ON u.id = o.solicitante_id
        WHERE o.id = ?
        """,
        (order_id,),
    )


@app.get("/api/compras/resumen")
def compras_summary(
    session: dict[str, Any] = Depends(compras_read),
) -> dict[str, int | float]:
    row = fetch_one("""
        SELECT
          (SELECT COUNT(*) FROM compras_proveedores WHERE estado = 'ACTIVO')
            AS proveedores_activos,
          (SELECT COUNT(*) FROM compras_ordenes) AS ordenes_totales,
          (SELECT COUNT(*) FROM compras_ordenes
           WHERE estado IN ('BORRADOR', 'APROBADA')) AS ordenes_abiertas,
          (SELECT COALESCE(SUM(monto_total), 0) FROM compras_ordenes
           WHERE estado NOT IN ('CANCELADA')) AS monto_comprometido
        """)
    assert row is not None
    return {
        "proveedores_activos": int(row["proveedores_activos"] or 0),
        "ordenes_totales": int(row["ordenes_totales"] or 0),
        "ordenes_abiertas": int(row["ordenes_abiertas"] or 0),
        "monto_comprometido": float(row["monto_comprometido"] or 0),
    }


@app.get("/api/compras/proveedores")
def compras_suppliers(
    session: dict[str, Any] = Depends(compras_read),
) -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT id, codigo, nombre, ruc, estado, fecha_creacion
        FROM compras_proveedores
        ORDER BY nombre
        """)


@app.post("/api/compras/proveedores")
def create_compras_supplier(
    payload: SupplierPayload,
    request: Request,
    session: dict[str, Any] = Depends(compras_write),
) -> dict[str, Any]:
    codigo = payload.codigo.strip().upper()
    nombre = payload.nombre.strip()
    ruc = (payload.ruc or "").strip() or None
    estado = normalize_estado(payload.estado)
    if not is_valid_code(codigo.replace("-", "_")):
        raise HTTPException(status_code=422, detail="Codigo de proveedor invalido.")
    if fetch_one(
        "SELECT 1 FROM compras_proveedores WHERE codigo = ? LIMIT 1",
        (codigo,),
    ):
        raise HTTPException(status_code=409, detail="El proveedor ya existe.")
    supplier_id = execute(
        """
        INSERT INTO compras_proveedores (codigo, nombre, ruc, estado, fecha_creacion)
        VALUES (?, ?, ?, ?, ?)
        """,
        (codigo, nombre, ruc, estado, now_iso()),
    )
    add_activity(
        int(session["usuario_id"]),
        "Creacion de proveedor",
        f"Proveedor {codigo} creado",
        request_client_ip(request),
        "compras",
    )
    return validate_active_row(get_supplier_by_id(supplier_id), "Proveedor")


@app.get("/api/compras/ordenes")
def compras_orders(
    session: dict[str, Any] = Depends(compras_read),
) -> list[dict[str, Any]]:
    return fetch_all("""
        SELECT o.id, o.numero, o.proveedor_id, p.nombre AS proveedor,
               o.solicitante_id, u.nombre AS solicitante,
               o.fecha_emision, o.fecha_entrega, o.monto_total, o.moneda, o.estado
        FROM compras_ordenes o
        JOIN compras_proveedores p ON p.id = o.proveedor_id
        JOIN usuarios u ON u.id = o.solicitante_id
        ORDER BY o.id DESC
        """)


@app.post("/api/compras/ordenes")
def create_compras_order(
    payload: PurchaseOrderPayload,
    request: Request,
    session: dict[str, Any] = Depends(compras_write),
) -> dict[str, Any]:
    numero = payload.numero.strip().upper()
    if not is_valid_code(numero.replace("-", "_")):
        raise HTTPException(status_code=422, detail="Numero de orden invalido.")
    supplier = validate_active_row(
        get_supplier_by_id(payload.proveedor_id),
        "Proveedor",
    )
    if normalize_estado(supplier.get("estado")) != "ACTIVO":
        raise HTTPException(status_code=422, detail="El proveedor no esta activo.")
    if fetch_one(
        "SELECT 1 FROM compras_ordenes WHERE numero = ? LIMIT 1",
        (numero,),
    ):
        raise HTTPException(status_code=409, detail="El numero de orden ya existe.")
    delivery_date = (payload.fecha_entrega or "").strip() or None
    if delivery_date:
        try:
            delivery_date = datetime.fromisoformat(delivery_date).date().isoformat()
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail="fecha_entrega debe usar formato ISO 8601.",
            ) from exc
    order_id = execute(
        """
        INSERT INTO compras_ordenes (
          numero, proveedor_id, solicitante_id, fecha_emision, fecha_entrega,
          monto_total, moneda, estado
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'BORRADOR')
        """,
        (
            numero,
            supplier["id"],
            session["usuario_id"],
            now_date(),
            delivery_date,
            float(payload.monto_total),
            payload.moneda.strip().upper(),
        ),
    )
    add_activity(
        int(session["usuario_id"]),
        "Creacion de orden de compra",
        f"Orden {numero} creada",
        request_client_ip(request),
        "compras",
    )
    return validate_active_row(get_purchase_order_by_id(order_id), "Orden")


@app.put("/api/compras/ordenes/{order_id}/estado")
def update_compras_order_status(
    order_id: int,
    payload: PurchaseOrderStatusPayload,
    request: Request,
    session: dict[str, Any] = Depends(compras_write),
) -> dict[str, Any]:
    current = validate_active_row(get_purchase_order_by_id(order_id), "Orden")
    current_status = normalize_estado(current.get("estado"), "BORRADOR")
    target_status = payload.estado
    allowed_transitions = {
        "BORRADOR": {"APROBADA", "CANCELADA"},
        "APROBADA": {"RECIBIDA", "CANCELADA"},
        "RECIBIDA": set(),
        "CANCELADA": set(),
    }
    if target_status != current_status and target_status not in allowed_transitions.get(
        current_status,
        set(),
    ):
        raise HTTPException(
            status_code=409,
            detail=f"Transicion no permitida: {current_status} -> {target_status}.",
        )
    execute(
        "UPDATE compras_ordenes SET estado = ? WHERE id = ?",
        (target_status, order_id),
    )
    add_activity(
        int(session["usuario_id"]),
        "Cambio de estado de compra",
        f"Orden {current['numero']}: {current_status} -> {target_status}",
        request_client_ip(request),
        "compras",
    )
    return validate_active_row(get_purchase_order_by_id(order_id), "Orden")


bootstrap_database()


if __name__ == "__main__":
    import os

    import uvicorn

    bind_host = os.getenv("HOST", "127.0.0.1")
    bind_port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host=bind_host, port=bind_port)
