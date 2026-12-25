from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class PlatformSettings:
    root_dir: Path
    app_env: str = "dev"
    headless: bool = False
    log_level: str = "INFO"
    public_base_url: str = "http://192.168.1.40:8010"
    db_url: str = "sqlite:///./data/app.db"
    database_path: str = "portal-data/accesos_menues.sqlite"
    access_dw_path: str = "portal-data/access_dw.sqlite"
    usuario_sistema: str = ""
    cors_origins: str = ""
    session_ttl_hours: int = 8
    cookie_secure: bool = False
    seed_demo_data: bool = True
    master_admin_name: str = "Administrador Master"
    master_user: str = ""
    master_password: str = field(default="", repr=False)
    master_admin_email: str = ""
    master_admin_password: str = field(default="", repr=False)
    allowed_email_domains: str = ""
    credentials_key: str = field(default="", repr=False)
    syspro_portal_url: str = "http://192.168.1.40/"
    odoo8_url: str = "http://192.168.1.2:8069"
    odoo19_url: str = "http://192.168.1.6:8069"
    security_mode: str = "disabled"
    security_base_url: str = ""
    security_context_path: str = "/api/security/context"
    security_authorize_path: str = "/api/security/authorize"
    security_service_identity: str = ""
    security_service_token: str = field(default="", repr=False)
    portal_sso_shared_secret: str = field(default="", repr=False)
    security_timeout_seconds: float = 3.0
    smtp_host: str = ""
    smtp_port: int = 25
    smtp_username: str = ""
    smtp_password: str = field(default="", repr=False)
    smtp_from_email: str = ""
    smtp_from_name: str = "Plataforma Corporativa"
    smtp_reply_to: str = ""
    smtp_auth_mode: str = "anonymous"
    smtp_use_ssl: bool = False
    smtp_use_tls: bool = False
    smtp_timeout_seconds: float = 10.0


def load_settings(root_dir: Path | None = None) -> PlatformSettings:
    root = root_dir or Path(__file__).resolve().parents[3]
    try:
        file_values = {
            key: value for key, value in dotenv_values(root / ".env").items() if value is not None
        }
    except OSError:
        file_values = {}
    values = {
        **file_values,
        **os.environ,
    }
    app_env = str(values.get("APP_ENV", "dev"))
    security_mode = str(values.get("PORTAL_SECURITY_MODE", "disabled")).strip().lower()
    if security_mode not in {"disabled", "shadow", "enforced"}:
        raise ValueError("PORTAL_SECURITY_MODE debe ser disabled, shadow o enforced.")
    default_seed = str(app_env.strip().lower() in {"dev", "development", "test"}).lower()
    default_cookie_secure = str(
        app_env.strip().lower() not in {"dev", "development", "test"}
    ).lower()
    return PlatformSettings(
        root_dir=root,
        app_env=app_env,
        headless=str(values.get("HEADLESS", "false")).lower() == "true",
        log_level=str(values.get("LOG_LEVEL", "INFO")),
        public_base_url=str(
            values.get("PORTAL_PUBLIC_BASE_URL", "http://192.168.1.40:8010")
        ).strip().rstrip("/"),
        db_url=str(values.get("DB_URL", "sqlite:///./data/app.db")),
        database_path=str(values.get("PORTAL_DB_PATH", "portal-data/accesos_menues.sqlite")),
        access_dw_path=str(values.get("PORTAL_ACCESS_DW_PATH", "portal-data/access_dw.sqlite")),
        usuario_sistema=str(values.get("USUARIO_SISTEMA", "")),
        cors_origins=str(values.get("CORS_ORIGINS", "")),
        session_ttl_hours=int(values.get("SESSION_TTL_HOURS", 8)),
        cookie_secure=str(values.get("COOKIE_SECURE", default_cookie_secure)).lower() == "true",
        seed_demo_data=str(values.get("SEED_DEMO_DATA", default_seed)).lower() == "true",
        master_admin_name=str(values.get("MASTER_ADMIN_NAME", "Administrador Master")).strip()
        or "Administrador Master",
        master_user=str(values.get("master_user", values.get("MASTER_USER", ""))).strip().lower(),
        master_password=str(values.get("master_password", values.get("MASTER_PASSWORD", ""))),
        master_admin_email=str(values.get("MASTER_ADMIN_EMAIL", "")).strip().lower(),
        master_admin_password=str(values.get("MASTER_ADMIN_PASSWORD", "")),
        allowed_email_domains=str(values.get("AUTH_ALLOWED_EMAIL_DOMAINS", "")).strip().lower(),
        credentials_key=str(values.get("PORTAL_CREDENTIALS_KEY", "")).strip(),
        syspro_portal_url=str(values.get("SYSPRO_PORTAL_URL", "http://192.168.1.40/")).strip(),
        odoo8_url=str(values.get("ODOO8_URL", "http://192.168.1.2:8069")).strip(),
        odoo19_url=str(values.get("ODOO_LOCAL_URL", "http://192.168.1.6:8069")).strip(),
        security_mode=security_mode,
        security_base_url=str(values.get("PORTAL_SECURITY_BASE_URL", "")).rstrip("/"),
        security_context_path=str(
            values.get("PORTAL_SECURITY_CONTEXT_PATH", "/api/security/context")
        ),
        security_authorize_path=str(
            values.get("PORTAL_SECURITY_AUTHORIZE_PATH", "/api/security/authorize")
        ),
        security_service_identity=str(values.get("PORTAL_SECURITY_SERVICE_IDENTITY", "")),
        security_service_token=str(values.get("PORTAL_SECURITY_SERVICE_TOKEN", "")),
        portal_sso_shared_secret=str(values.get("PORTAL_SSO_SHARED_SECRET", "")).strip(),
        security_timeout_seconds=float(values.get("PORTAL_SECURITY_TIMEOUT_SECONDS", 3)),
        smtp_host=str(values.get("SMTP_HOST", "")).strip(),
        smtp_port=int(str(values.get("SMTP_PORT", "25")).strip() or "25"),
        smtp_username=str(values.get("SMTP_USERNAME", "")).strip(),
        smtp_password=str(values.get("SMTP_PASSWORD", "")),
        smtp_from_email=str(values.get("SMTP_FROM_EMAIL", "")).strip(),
        smtp_from_name=str(
            values.get("SMTP_FROM_NAME", "Plataforma Corporativa")
        ).strip()
        or "Plataforma Corporativa",
        smtp_reply_to=str(values.get("SMTP_REPLY_TO", "")).strip(),
        smtp_auth_mode=str(values.get("SMTP_AUTH_MODE", "anonymous")).strip().lower()
        or "anonymous",
        smtp_use_ssl=str(values.get("SMTP_USE_SSL", "false")).lower() == "true",
        smtp_use_tls=str(values.get("SMTP_USE_TLS", "false")).lower() == "true",
        smtp_timeout_seconds=float(str(values.get("SMTP_TIMEOUT_SECONDS", "10")).strip() or "10"),
    )
