from __future__ import annotations

import atexit
import os
import re
import tempfile
from dataclasses import replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from shared.security import SecurityAIUnavailable

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "apps" / "accesos-menues" / "backend" / "main.py"

_IMPORT_DB = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
atexit.register(_IMPORT_DB.cleanup)
os.environ["PORTAL_DB_PATH"] = str(Path(_IMPORT_DB.name) / "import.sqlite")
os.environ["PORTAL_ACCESS_DW_PATH"] = str(Path(_IMPORT_DB.name) / "access_dw.sqlite")
os.environ["SEED_DEMO_DATA"] = "true"
os.environ["APP_ENV"] = "test"
os.environ["PORTAL_SECURITY_MODE"] = "disabled"
os.environ["MASTER_ADMIN_EMAIL"] = ""
os.environ["MASTER_ADMIN_PASSWORD"] = ""
os.environ["AUTH_ALLOWED_EMAIL_DOMAINS"] = "empresa.com,plastiempaques.com.ec"

spec = spec_from_file_location("accesos_menues_main", MODULE_PATH)
assert spec and spec.loader
module = module_from_spec(spec)
spec.loader.exec_module(module)

EXPECTED_PORTALS = {
    "ACCESOS",
    "COMPRAS",
    "COMERCIALIA",
    "COTIZADOR",
    "RRHH_SIMULACION",
    "RRHH_ASISTENTE_IA",
    "MARCACION_7TIME",
    "BG_PYG",
    "RESPALDOS_SYSPRO",
    "ASISTENTE_RESPALDOS",
    "TUTORIALS",
    "PORTAL_MONITOR",
    "DOCUMENTOS_ELECTRONICOS",
    "SYSPROMOM",
    "SIMULADOR_COSTOS",
}


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    module.DB_PATH = tmp_path / "accesos_menues.sqlite"
    module.ACCESS_DW_PATH = tmp_path / "access_dw.sqlite"
    module.bootstrap_database()
    module.LOGIN_FAILURES.clear()
    return TestClient(module.app)


def login(client: TestClient, email: str) -> TestClient:
    response = client.post(
        "/api/auth/login",
        json={"correo": email, "password": "Plataforma123!"},
    )
    assert response.status_code == 200
    return client


def csrf(client: TestClient) -> str:
    token = client.cookies.get("plataforma_csrf")
    assert token
    return token


def admin_client(client: TestClient) -> TestClient:
    return login(client, "joseph@empresa.com")


def basic_client(client: TestClient) -> TestClient:
    return login(client, "luis.paredes@empresa.com")


def test_fresh_database_bootstrap_is_idempotent(client: TestClient) -> None:
    module.bootstrap_database()
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert "db_url" not in health.json()
    assert "root_dir" not in health.json()


def test_master_admin_environment_provisions_super_admin(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        module,
        "SETTINGS",
        replace(
            module.SETTINGS,
            seed_demo_data=False,
            master_admin_name="Master QA",
            master_user="adminqa",
            master_password="MasterPassword123!",
            master_admin_email="",
            master_admin_password="",
        ),
    )
    module.DB_PATH = tmp_path / "master.sqlite"
    module.ACCESS_DW_PATH = tmp_path / "master_access_dw.sqlite"
    module.bootstrap_database()
    test_client = TestClient(module.app)

    login_response = test_client.post(
        "/api/auth/login",
        json={
            "usuario": "adminqa",
            "password": "MasterPassword123!",
        },
    )
    assert login_response.status_code == 200
    user = module.fetch_one(
        """
        SELECT u.id, u.usuario_login, u.estado, r.codigo AS rol
        FROM usuarios u
        JOIN usuarios_roles ur ON ur.usuario_id = u.id
        JOIN roles r ON r.id = ur.rol_id
        WHERE u.usuario_login = ?
        """,
        ("adminqa",),
    )
    assert user and user["estado"] == "ACTIVO"
    assert user["usuario_login"] == "adminqa"
    assert user["rol"] == "SUPER_ADMIN"
    context = test_client.get("/api/portal/contexto")
    assert context.status_code == 200
    assert {portal["codigo"] for portal in context.json()["portales"]} == EXPECTED_PORTALS


@pytest.mark.parametrize(
    "route",
    [
        "/api/dashboard/resumen",
        "/api/usuarios",
        "/api/roles",
        "/api/grupos",
        "/api/menus",
        "/api/modulos",
        "/api/opciones",
        "/api/sesiones",
        "/api/sesiones/activas",
        "/api/permisos",
        "/api/permisos/matriz",
        "/api/logs/actividad",
        "/api/log-accesos",
        "/api/portal/estado",
        "/api/portal/modulo/COMPRAS",
        "/api/dw/access/status",
        "/api/usuarios/1/contexto",
        "/api/compras/resumen",
        "/api/compras/proveedores",
        "/api/compras/ordenes",
    ],
)
def test_sensitive_reads_require_session(
    client: TestClient,
    route: str,
) -> None:
    response = client.get(route)
    assert response.status_code == 401
    payload = response.json()
    assert payload["ok"] is False
    assert payload["error"]["code"] == "UNAUTHORIZED"


def test_login_uses_httponly_cookie_and_never_returns_token(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/auth/login",
        json={
            "correo": "joseph@empresa.com",
            "password": "Plataforma123!",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert "token" not in payload
    assert client.cookies.get("plataforma_session")
    assert client.cookies.get("plataforma_csrf")
    set_cookie = response.headers.get("set-cookie", "").lower()
    assert "httponly" in set_cookie
    assert "samesite=lax" in set_cookie
    active = client.get("/api/auth/session").json()
    assert "token" not in active
    assert "csrf_token" not in active


def test_login_rate_limit_blocks_repeated_failures(client: TestClient) -> None:
    payload = {
        "correo": "joseph@empresa.com",
        "password": "incorrecta",
    }
    for _ in range(module.LOGIN_MAX_FAILURES):
        assert client.post("/api/auth/login", json=payload).status_code == 401
    blocked = client.post("/api/auth/login", json=payload)
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "TOO_MANY_REQUESTS"


def test_login_activity_does_not_invalidate_access_cache(client: TestClient) -> None:
    before = module.fetch_one("SELECT version FROM access_meta WHERE id = 1")
    admin_client(client)
    after = module.fetch_one("SELECT version FROM access_meta WHERE id = 1")
    assert before and after
    assert int(before["version"]) == int(after["version"])


def test_only_configured_email_domains_are_allowed(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    admin_client(client)
    rejected = client.post(
        "/api/usuarios",
        json={
            "nombre": "Externo",
            "correo": "externo@otrodominio.com",
            "estado": "ACTIVO",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert rejected.status_code == 422

    monkeypatch.setattr(
        module,
        "SETTINGS",
        replace(
            module.SETTINGS,
            allowed_email_domains="plastiempaques.com.ec",
        ),
    )
    login_response = client.post(
        "/api/auth/login",
        json={
            "correo": "joseph@empresa.com",
            "password": "Plataforma123!",
        },
    )
    assert login_response.status_code == 401


def test_admin_responses_do_not_leak_password_hash_or_session_token(
    client: TestClient,
) -> None:
    admin_client(client)
    users = client.get("/api/usuarios")
    sessions = client.get("/api/sesiones")
    assert users.status_code == 200
    assert sessions.status_code == 200
    assert all("password_hash" not in row for row in users.json())
    assert all("token" not in row for row in sessions.json())
    assert all("csrf_token" not in row for row in sessions.json())


def test_user_can_be_edited_and_password_changed_afterward(
    client: TestClient,
) -> None:
    admin_client(client)
    email = f"editable.{uuid4().hex[:8]}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "nombre": "Usuario Editable",
            "correo": email,
            "cargo": "Analista",
            "estado": "ACTIVO",
            "password_plain": "InitialPass123!",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    user_id = created.json()["id"]

    edited = client.put(
        f"/api/usuarios/{user_id}",
        json={"nombre": "Usuario Actualizado", "cargo": "Supervisor"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert edited.status_code == 200
    assert edited.json()["nombre"] == "Usuario Actualizado"
    assert edited.json()["cargo"] == "Supervisor"

    login_before_password_change = TestClient(module.app).post(
        "/api/auth/login",
        json={"correo": email, "password": "InitialPass123!"},
    )
    assert login_before_password_change.status_code == 200

    changed_password = client.put(
        f"/api/usuarios/{user_id}",
        json={"password_plain": "UpdatedPass456!"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert changed_password.status_code == 200
    login_after_password_change = TestClient(module.app).post(
        "/api/auth/login",
        json={"correo": email, "password": "UpdatedPass456!"},
    )
    assert login_after_password_change.status_code == 200


def test_user_login_module_checks_and_forced_password_change(
    client: TestClient,
) -> None:
    admin_client(client)
    suffix = uuid4().hex[:8]
    username = f"usuario.{suffix}"
    email = f"usuario.{suffix}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "usuario_login": username,
            "nombre": "Usuario con Accesos",
            "correo": email,
            "estado": "ACTIVO",
            "password_plain": "InitialPass123!",
            "must_change_password": True,
            "modulos_permitidos": ["COMPRAS"],
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    created_body = created.json()
    assert created_body["usuario_login"] == username
    assert created_body["must_change_password"] is True
    module_access = {
        item["codigo"]: item["acceso"]
        for item in created_body["accesos_modulos"]
    }
    assert module_access["COMPRAS"] is True
    assert module_access["COMERCIALIA"] is False
    user_id = created_body["id"]

    user_client = TestClient(module.app)
    login_response = user_client.post(
        "/api/auth/login",
        json={"usuario": username, "password": "InitialPass123!"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["must_change_password"] is True
    blocked_context = user_client.get("/api/portal/contexto")
    assert blocked_context.status_code == 403

    changed = user_client.post(
        "/api/auth/change-password",
        json={"password_nueva": "ForcedNewPass456!"},
        headers={"X-CSRF-Token": csrf(user_client)},
    )
    assert changed.status_code == 200
    assert changed.json()["must_change_password"] is False
    allowed_context = user_client.get("/api/portal/contexto")
    assert allowed_context.status_code == 200

    old_login = TestClient(module.app).post(
        "/api/auth/login",
        json={"usuario": username, "password": "InitialPass123!"},
    )
    assert old_login.status_code == 401
    new_login = TestClient(module.app).post(
        "/api/auth/login",
        json={"usuario": username, "password": "ForcedNewPass456!"},
    )
    assert new_login.status_code == 200
    assert new_login.json()["must_change_password"] is False
    context = new_login.json()
    assert context["usuario_login"] == username

    updated = client.put(
        f"/api/usuarios/{user_id}",
        json={
            "usuario_login": username,
            "modulos_permitidos": ["COMPRAS", "COMERCIALIA"],
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert updated.status_code == 200
    updated_access = {
        item["codigo"]: item["acceso"]
        for item in updated.json()["accesos_modulos"]
    }
    assert updated_access["COMPRAS"] is True
    assert updated_access["COMERCIALIA"] is True
    catalog = client.get("/api/modulos-acceso")
    assert catalog.status_code == 200
    assert any(item["codigo"] == "COMPRAS" for item in catalog.json())


def test_credential_code_is_emailed_hashed_and_redeemed(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    admin_client(client)
    suffix = uuid4().hex[:8]
    email = f"codigo.{suffix}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "usuario_login": f"codigo.{suffix}",
            "nombre": "Usuario Codigo",
            "correo": email,
            "estado": "ACTIVO",
            "password_plain": "InitialPass123!",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    user_id = created.json()["id"]

    sent: list[dict[str, str]] = []
    monkeypatch.setattr(
        module,
        "send_email",
        lambda settings, **kwargs: sent.append(kwargs),
    )
    response = client.post(
        f"/api/usuarios/{user_id}/credencial/codigo",
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["enviado"] is True
    assert body["correo"] == email
    assert body["expira_minutos"] == 15
    assert len(sent) == 1
    assert sent[0]["to"] == email
    match = re.search(r"\b(\d{6})\b", sent[0]["body"])
    assert match
    code = match.group(1)

    stored = module.fetch_one(
        """
        SELECT codigo_hash
        FROM usuario_codigos_credencial
        WHERE usuario_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id,),
    )
    assert stored
    assert code not in stored["codigo_hash"]

    wrong = TestClient(module.app).post(
        "/api/auth/credential-code",
        json={
            "correo": email,
            "codigo": "000000" if code != "000000" else "111111",
            "password_nueva": "CodeNewPass789!",
        },
    )
    assert wrong.status_code == 401

    redeem = TestClient(module.app).post(
        "/api/auth/credential-code",
        json={
            "correo": email,
            "codigo": code,
            "password_nueva": "CodeNewPass789!",
        },
    )
    assert redeem.status_code == 200
    reused = TestClient(module.app).post(
        "/api/auth/credential-code",
        json={
            "correo": email,
            "codigo": code,
            "password_nueva": "AnotherPass999!",
        },
    )
    assert reused.status_code == 401
    new_login = TestClient(module.app).post(
        "/api/auth/login",
        json={"correo": email, "password": "CodeNewPass789!"},
    )
    assert new_login.status_code == 200


def test_new_user_without_selected_modules_is_not_blocked_from_role_access(
    client: TestClient,
) -> None:
    admin_client(client)
    suffix = uuid4().hex[:8]
    email = f"rol.{suffix}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "usuario_login": f"rol.{suffix}",
            "nombre": "Usuario Rol",
            "correo": email,
            "estado": "ACTIVO",
            "password_plain": "RolePass123!",
            "modulos_permitidos": [],
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    user_id = created.json()["id"]
    role_id = next(
        role["id"]
        for role in client.get("/api/roles").json()
        if role["codigo"] == "SUPER_ADMIN"
    )
    assigned = client.post(
        f"/api/usuarios/{user_id}/roles",
        json={"rol_id": role_id},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert assigned.status_code == 200
    users = client.get("/api/usuarios").json()
    updated = next(user for user in users if user["id"] == user_id)
    access = {item["codigo"]: item["acceso"] for item in updated["accesos_modulos"]}
    assert access["COMERCIALIA"] is True
    assert access["COMPRAS"] is True
    revoked = client.put(
        f"/api/usuarios/{user_id}",
        json={"modulos_permitidos": []},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert revoked.status_code == 200
    revoked_access = {
        item["codigo"]: item["acceso"] for item in revoked.json()["accesos_modulos"]
    }
    assert revoked_access["COMERCIALIA"] is False
    assert revoked_access["COMPRAS"] is False


def test_external_portal_access_is_encrypted_and_revealable(
    client: TestClient,
) -> None:
    admin_client(client)
    email = f"externo.{uuid4().hex[:8]}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "nombre": "Usuario Externo",
            "correo": email,
            "estado": "ACTIVO",
            "password_plain": "PortalPass123!",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    user_id = created.json()["id"]
    headers = {"X-CSRF-Token": csrf(client)}

    saved = client.put(
        f"/api/usuarios/{user_id}/accesos-externos/SYSPRO",
        json={
            "usuario_externo": "operador.syspro",
            "clave_externa": "SysproSecret789!",
            "perfil": "Supervisor",
            "url_acceso": "http://192.168.1.40/",
            "notas": "Ambiente de produccion",
            "ejecutable": r"C:\SYSPRO61\BASE\IMPCSC.EXE",
            "wcf": "192.168.1.4:1978",
            "basedir": "0",
            "compania": "1",
            "modo_completo": True,
            "estado": "ACTIVO",
        },
        headers=headers,
    )
    assert saved.status_code == 200
    saved_payload = saved.json()
    assert saved_payload["configurado"] is True
    assert saved_payload["clave_configurada"] is True
    assert saved_payload["ejecutable"] == r"C:\SYSPRO61\BASE\IMPCSC.EXE"
    assert saved_payload["wcf"] == "192.168.1.4:1978"
    assert saved_payload["basedir"] == "0"
    assert saved_payload["compania"] == "1"
    assert saved_payload["modo_completo"] is True
    assert "clave_externa" not in saved_payload
    assert "clave_cifrada" not in saved_payload

    stored = module.fetch_one(
        """
        SELECT clave_cifrada, ejecutable, wcf, basedir, compania, modo_completo
        FROM usuario_accesos_externos
        WHERE usuario_id = ? AND sistema = 'SYSPRO'
        """,
        (user_id,),
    )
    assert stored and stored["clave_cifrada"]
    assert stored["clave_cifrada"] != "SysproSecret789!"
    assert "SysproSecret789!" not in stored["clave_cifrada"]
    assert stored["ejecutable"] == r"C:\SYSPRO61\BASE\IMPCSC.EXE"
    assert stored["wcf"] == "192.168.1.4:1978"
    assert stored["basedir"] == "0"
    assert stored["compania"] == "1"
    assert stored["modo_completo"] == 1

    accesses = client.get(f"/api/usuarios/{user_id}/accesos-externos")
    assert accesses.status_code == 200
    syspro = next(item for item in accesses.json() if item["sistema"] == "SYSPRO")
    assert syspro["usuario_externo"] == "operador.syspro"
    assert "clave_externa" not in syspro

    reveal = client.post(
        f"/api/usuarios/{user_id}/accesos-externos/SYSPRO/clave",
        headers=headers,
    )
    assert reveal.status_code == 200
    assert reveal.json()["clave_externa"] == "SysproSecret789!"

    users = client.get("/api/usuarios").json()
    matched = next(user for user in users if user["id"] == user_id)
    assert any(item["sistema"] == "SYSPRO" for item in matched["accesos_externos"])


def test_external_launch_builds_syspro_command_and_odoo_url(
    client: TestClient,
) -> None:
    admin_client(client)
    suffix = uuid4().hex[:8]
    email = f"launch.{suffix}@empresa.com"
    created = client.post(
        "/api/usuarios",
        json={
            "usuario_login": f"launch.{suffix}",
            "nombre": "Usuario Lanzador",
            "correo": email,
            "estado": "ACTIVO",
            "password_plain": "LaunchPass123!",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert created.status_code == 200
    user_id = created.json()["id"]
    headers = {"X-CSRF-Token": csrf(client)}

    syspro_saved = client.put(
        f"/api/usuarios/{user_id}/accesos-externos/SYSPRO",
        json={
            "usuario_externo": "operador.syspro",
            "clave_externa": "SysproSecret789!",
            "perfil": "Administrador",
            "url_acceso": "http://192.168.1.40/",
            "ejecutable": r"C:\SYSPRO61\BASE\IMPCSC.EXE",
            "wcf": "192.168.1.4:1978",
            "basedir": "0",
            "compania": "1",
            "modo_completo": True,
            "estado": "ACTIVO",
        },
        headers=headers,
    )
    assert syspro_saved.status_code == 200
    odoo_saved = client.put(
        f"/api/usuarios/{user_id}/accesos-externos/ODOO19",
        json={
            "usuario_externo": "usuario.odoo",
            "clave_externa": "OdooSecret123!",
            "url_acceso": "http://192.168.1.6:8069/web/login?redirect=%2Fodoo%3F",
            "estado": "ACTIVO",
        },
        headers=headers,
    )
    assert odoo_saved.status_code == 200

    user_client = TestClient(module.app)
    login_response = user_client.post(
        "/api/auth/login",
        json={"correo": email, "password": "LaunchPass123!"},
    )
    assert login_response.status_code == 200
    context = user_client.get("/api/portal/contexto")
    assert context.status_code == 200
    external = {item["sistema"]: item for item in context.json()["accesos_externos"]}
    assert {"SYSPRO", "ODOO19"} <= set(external)
    assert "clave_externa" not in external["SYSPRO"]
    assert "clave_cifrada" not in external["SYSPRO"]

    launch = user_client.post(
        "/api/portal/accesos-externos/SYSPRO/lanzar",
        headers={
            "X-CSRF-Token": csrf(user_client),
            "Origin": "http://192.168.1.40:8010",
        },
    )
    assert launch.status_code == 200
    launch_payload = launch.json()
    assert launch_payload["modo"] == "protocolo"
    assert launch_payload["protocolo_url"].startswith("syspro://launch?")
    assert "SysproSecret789!" not in launch_payload["protocolo_url"]
    launch_query = parse_qs(urlparse(launch_payload["protocolo_url"]).query)
    assert launch_query["server"] == ["http://192.168.1.40:8010"]
    token = launch_query["token"][0]

    redeemed = TestClient(module.app).post(
        "/api/external-launch/redeem",
        json={"token": token},
    )
    assert redeemed.status_code == 200
    command_payload = redeemed.json()
    assert command_payload["ejecutable"] == r"C:\SYSPRO61\BASE\IMPCSC.EXE"
    command = command_payload["comando"]
    assert "/WCF=192.168.1.4:1978" in command
    assert "/BASEDIR=0" in command
    assert "/oper=operador.syspro" in command
    assert "/pass=SysproSecret789!" in command
    assert "/comp=1" in command
    assert " /F" in command

    reused = TestClient(module.app).post(
        "/api/external-launch/redeem",
        json={"token": token},
    )
    assert reused.status_code == 401

    visible_command = user_client.post(
        "/api/portal/accesos-externos/SYSPRO/comando",
        headers={"X-CSRF-Token": csrf(user_client)},
    )
    assert visible_command.status_code == 200
    assert "/pass=SysproSecret789!" in visible_command.json()["comando"]

    odoo_launch = user_client.post(
        "/api/portal/accesos-externos/ODOO19/lanzar",
        headers={"X-CSRF-Token": csrf(user_client)},
    )
    assert odoo_launch.status_code == 200
    assert odoo_launch.json()["modo"] == "url"
    assert odoo_launch.json()["url_acceso"] == (
        "http://192.168.1.6:8069/web/login?redirect=%2Fodoo%3F"
    )

    admin_without_access = client.post(
        "/api/portal/accesos-externos/SYSPRO/lanzar",
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert admin_without_access.status_code == 403


def test_cookie_writes_require_csrf_header(client: TestClient) -> None:
    admin_client(client)
    payload = {"codigo": "CSRF_TEST", "nombre": "CSRF Test"}
    missing = client.post("/api/roles", json=payload)
    assert missing.status_code == 403
    assert missing.json()["error"]["code"] == "FORBIDDEN"
    accepted = client.post(
        "/api/roles",
        json=payload,
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert accepted.status_code == 200


def test_basic_user_cannot_read_or_write_admin_resources(
    client: TestClient,
) -> None:
    basic_client(client)
    assert client.get("/api/usuarios").status_code == 403
    assert client.get("/api/roles").status_code == 403
    assert client.get("/api/sesiones").status_code == 403
    create_role = client.post(
        "/api/roles",
        json={"codigo": "BASIC_FORBIDDEN", "nombre": "No autorizado"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert create_role.status_code == 403
    context = client.get("/api/portal/contexto")
    assert context.status_code == 200
    assert context.json()["portales"] == []


def test_permission_resolution_honors_scope_and_deny_precedence(
    client: TestClient,
) -> None:
    admin_client(client)
    headers = {"X-CSRF-Token": csrf(client)}
    option_users = next(
        option for option in client.get("/api/opciones").json() if option["codigo"] == "OP_USERS"
    )
    option_id = int(option_users["id"])

    read_grant = client.put(
        f"/api/permisos/rol/5/{option_id}",
        json={"permiso": "SOLO_LECTURA"},
        headers=headers,
    )
    assert read_grant.status_code == 200

    basic = basic_client(TestClient(module.app))
    assert basic.get("/api/usuarios").status_code == 200
    assert (
        basic.post(
            "/api/usuarios",
            json={
                "nombre": "No permitido",
                "correo": "no.permitido@empresa.com",
                "estado": "ACTIVO",
            },
            headers={"X-CSRF-Token": csrf(basic)},
        ).status_code
        == 403
    )

    deny_user = client.put(
        f"/api/permisos/usuario/5/{option_id}",
        json={"permiso": "DENEGADO"},
        headers=headers,
    )
    assert deny_user.status_code == 200
    assert basic.get("/api/usuarios").status_code == 403

    client.delete(
        f"/api/permisos/usuario/5/{option_id}",
        headers=headers,
    )
    assert basic.get("/api/usuarios").status_code == 200


def test_role_matrix_is_calculated_from_stored_permissions(
    client: TestClient,
) -> None:
    admin_client(client)
    matrix = client.get("/api/permisos/matriz")
    assert matrix.status_code == 200
    payload = matrix.json()
    assert payload["headers"][0] == "Opcion / Recurso"
    assert len(payload["rows"]) == len(client.get("/api/opciones").json())
    first_role_column = payload["headers"][1]
    assert first_role_column in {role["nombre"] for role in client.get("/api/roles").json()}


def test_portal_context_is_filtered_and_authorization_uses_catalog(
    client: TestClient,
) -> None:
    admin_client(client)
    context = client.get("/api/portal/contexto")
    assert context.status_code == 200
    assert context.headers["X-Access-Data-Source"] == "access-dw-cache"
    assert "access-context" in context.headers["Server-Timing"]
    body = context.json()
    portal_codes = {portal["codigo"] for portal in body["portales"]}
    assert portal_codes == EXPECTED_PORTALS
    assert all(
        option["codigo"] != "OP_DASH" or option["permiso"] in {"PERMITIDO", "SOLO_LECTURA"}
        for option in body["permisos"]["opciones"]
    )

    decision = client.post(
        "/api/portal/autorizar",
        json={
            "portal_codigo": "ACCESOS",
            "recurso": "https://atacante.example",
            "accion": "abrir",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert decision.status_code == 200
    payload = decision.json()
    assert payload["allow"] is True
    assert payload["destination"] == "/apps/accesos-menues/frontend/index.html"
    assert "atacante" not in payload["destination"]

    cotizador = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "COTIZADOR", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert cotizador.status_code == 200
    assert cotizador.json()["allow"] is True
    assert cotizador.json()["destination"] == "http://192.168.1.40:8100/"


def test_access_dw_status_reports_materialized_cache(client: TestClient) -> None:
    admin_client(client)
    status_response = client.get("/api/dw/access/status")
    assert status_response.status_code == 200
    payload = status_response.json()
    assert payload["mode"] == "materialized-cache"
    assert payload["dw_ready"] is True
    assert payload["dw_bytes"] > 0
    assert payload["cached_users"] >= 1
    assert payload["materialized_rows"] >= len(EXPECTED_PORTALS)


def test_portal_launch_ticket_is_single_use_and_scoped_to_module(
    client: TestClient,
) -> None:
    admin_client(client)
    decision = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "COMPRAS", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert decision.status_code == 200
    launch_url = decision.json()["launch_url"]
    assert launch_url
    query = parse_qs(urlparse(launch_url).query)
    ticket = query["portal_ticket"][0]
    assert query["return_to"] == ["/portal-corporativo/"]

    module_client = TestClient(module.app)
    validated = module_client.post(
        "/api/portal/launch/validate",
        json={"ticket": ticket},
    )
    assert validated.status_code == 200
    payload = validated.json()
    assert payload["portal"]["codigo"] == "COMPRAS"
    assert "usuario_login" in payload["usuario"]
    assert payload["return_to"] == "/portal-corporativo/"
    assert payload["credential_mode"] == "one_time_launch_ticket"
    assert {access["codigo"] for access in payload["accesos"]} == {
        "OP_COMPRAS_VER",
        "OP_COMPRAS_GESTION",
    }

    replay = TestClient(module.app).post(
        "/api/portal/launch/validate",
        json={"ticket": ticket},
    )
    assert replay.status_code == 401


def test_portal_open_redirect_hands_control_to_authorized_module(
    client: TestClient,
) -> None:
    admin_client(client)
    response = client.get(
        "/portal/abrir/COMPRAS",
        follow_redirects=False,
    )
    assert response.status_code == 302
    location = response.headers["location"]
    query = parse_qs(urlparse(location).query)
    assert query["portal_ticket"]
    assert query["return_to"] == ["/portal-corporativo/"]
    assert "/apps/compras/frontend/index.html" in location


def test_launch_ticket_is_revoked_when_portal_session_closes(
    client: TestClient,
) -> None:
    admin_client(client)
    decision = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "COTIZADOR", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    ticket = parse_qs(urlparse(decision.json()["launch_url"]).query)["portal_ticket"][0]
    assert (
        client.post(
            "/api/auth/logout",
            headers={"X-CSRF-Token": csrf(client)},
        ).status_code
        == 200
    )
    revoked = TestClient(module.app).post(
        "/api/portal/launch/validate",
        json={"ticket": ticket},
    )
    assert revoked.status_code == 401


def test_module_context_endpoint_returns_only_that_module_accesses(
    client: TestClient,
) -> None:
    admin_client(client)
    response = client.get("/api/portal/modulo/COMPRAS")
    assert response.status_code == 200
    payload = response.json()
    assert payload["portal"]["codigo"] == "COMPRAS"
    assert all(access["codigo"].startswith("OP_COMPRAS_") for access in payload["accesos"])


def test_portal_authorization_denies_unauthorized_user(
    client: TestClient,
) -> None:
    basic_client(client)
    decision = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "ACCESOS", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert decision.status_code == 200
    assert decision.json()["allow"] is False
    assert decision.json()["destination"] is None


def test_enforced_security_ai_fails_closed_when_unavailable(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    admin_client(client)

    class UnavailableSecurityAI:
        mode = "enforced"
        active = True

        def authorize(self, **kwargs: object) -> object:
            raise SecurityAIUnavailable("offline")

    monkeypatch.setattr(module, "SECURITY_AI", UnavailableSecurityAI())
    decision = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "ACCESOS", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert decision.status_code == 200
    assert decision.json()["allow"] is False
    assert decision.json()["reason"] == "security_ai_unavailable"


def test_shadow_security_ai_cannot_override_local_denial(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    basic_client(client)

    class AllowingSecurityAI:
        mode = "shadow"
        active = True

        def authorize(self, **kwargs: object) -> object:
            return type(
                "Decision",
                (),
                {"allowed": True, "reason": "remote_allow", "destination": None},
            )()

    monkeypatch.setattr(module, "SECURITY_AI", AllowingSecurityAI())
    decision = client.post(
        "/api/portal/autorizar",
        json={"portal_codigo": "ACCESOS", "accion": "abrir"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert decision.status_code == 200
    assert decision.json()["allow"] is False
    assert decision.json()["shadow_result"] == "allow"


def test_access_logging_binds_identity_to_authenticated_user(
    client: TestClient,
) -> None:
    basic_client(client)
    response = client.post(
        "/api/log-accesos/inicio",
        json={
            "usuario_id": 1,
            "programa_nombre": "Prueba",
            "programa_url": "/prueba",
            "estado": "EN_PROGRESO",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert response.status_code == 200
    row = module.fetch_one(
        "SELECT usuario_id FROM log_accesos WHERE id = ?",
        (int(response.json()["id"]),),
    )
    assert row and int(row["usuario_id"]) == 5


def test_logout_revokes_session_and_clears_cookies(client: TestClient) -> None:
    admin_client(client)
    response = client.post(
        "/api/auth/logout",
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert response.status_code == 200
    assert client.get("/api/auth/session").status_code == 401
    assert not client.cookies.get("plataforma_session")


def test_menu_rejects_unsafe_destination(client: TestClient) -> None:
    admin_client(client)
    response = client.post(
        "/api/menus",
        json={
            "codigo": "UNSAFE_MENU",
            "nombre": "Menu inseguro",
            "portal_id": 1,
            "modulo_id": 1,
            "url": "javascript:alert(1)",
        },
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert response.status_code == 422


def test_corporate_and_access_frontends_are_served(client: TestClient) -> None:
    root = client.get("/", follow_redirects=False)
    assert root.status_code == 307
    assert root.headers["location"] == "/portal-corporativo/"
    assert client.get("/portal-corporativo/").status_code == 200
    assert client.get("/portal-corporativo/styles.css").status_code == 200
    assert "/shared-ui/rail.css" in client.get("/portal-corporativo/index.html").text
    for image in (
        "ventas.svg",
        "compras.svg",
        "rrhh.svg",
        "finanzas.svg",
        "produccion.svg",
        "marcacion.svg",
        "documentos.svg",
        "costos.svg",
    ):
        assert client.get(f"/portal-corporativo/assets/modules/{image}").status_code == 200
    portal_script = client.get("/portal-corporativo/app.js").text
    assert 'title: "Inteligencia Comercial"' in portal_script
    assert "Ir al portal" in portal_script
    assert 'title: "Compras"' in portal_script
    assert 'title: "RRHH"' in portal_script
    assert 'title: "Finanzas"' in portal_script
    assert 'title: "Manufactura"' in portal_script
    assert 'title: "Marcación 7 Time"' in portal_script
    assert 'title: "Documentos Electrónicos"' in portal_script
    assert 'title: "Simulador de Costos"' in portal_script
    assert "SysproMOM · Management of Manufacturing" in portal_script
    assert client.get("/shared-ui/rail.css").status_code == 200
    assert client.get("/shared-ui/credentials.css").status_code == 200
    assert client.get("/shared-ui/assets/pesa.gif").status_code == 200
    assert client.get("/shared-ui/assets/accesos-digitales.webp").status_code == 200
    assert client.get("/shared-ui/assets/edificio-plastiempaques.png").status_code == 200
    assert client.get("/shared-ui/launcher/syspro-launch.ps1").status_code == 200
    assert client.get("/shared-ui/launcher/install-syspro-launcher.ps1").status_code == 200
    assert client.get("/apps/accesos-menues/frontend/index.html").status_code == 200
    assert client.get("/apps/compras/frontend/index.html").status_code == 200
    assert "/shared-ui/rail.css" in client.get("/apps/accesos-menues/frontend/index.html").text
    assert "/shared-ui/credentials.css" in client.get("/apps/accesos-menues/frontend/index.html").text
    assert "is-auth-checking" in client.get("/apps/accesos-menues/frontend/index.html").text
    assert "body.AccesosMenuesApp.LoginOnly" in client.get("/static/styles.css").text
    assert (
        "/web/login?db=ODOOPESA&redirect=%2Fodoo%3F"
        in client.get("/apps/accesos-menues/frontend/app.js").text
    )
    assert "/shared-ui/rail.css" in client.get("/apps/compras/frontend/index.html").text


def test_frontends_do_not_store_session_tokens_in_web_storage(
    client: TestClient,
) -> None:
    corporate = client.get("/portal-corporativo/app.js").text
    access = client.get("/apps/accesos-menues/frontend/app.js").text
    compras = client.get("/apps/compras/frontend/app.js").text
    for script in (corporate, access, compras):
        assert "localStorage" not in script
        assert "sessionStorage" not in script
        assert "X-Session-Token" not in script
    assert "/api/portal/autorizar" in corporate


def test_compras_dashboard_uses_real_data_and_validates_permissions(
    client: TestClient,
) -> None:
    admin_client(client)
    summary = client.get("/api/compras/resumen")
    assert summary.status_code == 200
    assert summary.json()["proveedores_activos"] == 2
    assert summary.json()["ordenes_totales"] == 1

    headers = {"X-CSRF-Token": csrf(client)}
    supplier = client.post(
        "/api/compras/proveedores",
        json={
            "codigo": "PRV-TEST",
            "nombre": "Proveedor de Prueba",
            "ruc": "1799999999001",
        },
        headers=headers,
    )
    assert supplier.status_code == 200
    supplier_id = supplier.json()["id"]

    order = client.post(
        "/api/compras/ordenes",
        json={
            "numero": "OC-TEST-001",
            "proveedor_id": supplier_id,
            "fecha_entrega": "2027-01-15",
            "monto_total": 2500,
            "moneda": "USD",
        },
        headers=headers,
    )
    assert order.status_code == 200
    assert order.json()["estado"] == "BORRADOR"
    order_id = order.json()["id"]

    approved = client.put(
        f"/api/compras/ordenes/{order_id}/estado",
        json={"estado": "APROBADA"},
        headers=headers,
    )
    assert approved.status_code == 200
    assert approved.json()["estado"] == "APROBADA"
    assert client.get("/api/compras/resumen").json()["ordenes_totales"] == 2


def test_compras_read_only_role_cannot_write(client: TestClient) -> None:
    login(client, "maria.jaramillo@empresa.com")
    assert client.get("/api/compras/resumen").status_code == 200
    response = client.post(
        "/api/compras/proveedores",
        json={"codigo": "PRV-READONLY", "nombre": "No permitido"},
        headers={"X-CSRF-Token": csrf(client)},
    )
    assert response.status_code == 403
