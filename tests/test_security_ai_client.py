from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from shared.config.settings import PlatformSettings
from shared.security import SecurityAIClient, SecurityAIUnavailable


def settings(mode: str = "shadow") -> PlatformSettings:
    return PlatformSettings(
        root_dir=Path("."),
        security_mode=mode,
        security_base_url="http://security-ai.test",
        security_service_identity="plataforma-corporativa",
        security_service_token="service-token",
        security_timeout_seconds=1,
    )


def test_disabled_client_never_calls_remote_service() -> None:
    calls: list[httpx.Request] = []
    client = SecurityAIClient(
        settings("disabled"),
        transport=httpx.MockTransport(lambda request: calls.append(request)),
    )
    with pytest.raises(SecurityAIUnavailable):
        client.context({"id": 1, "correo": "user@example.com"})
    assert calls == []


def test_shadow_authorize_sends_contract_and_parses_allow() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["method"] = request.method
        captured["path"] = request.url.path
        captured["service"] = request.headers.get("X-Service-Identity")
        captured["authorization"] = request.headers.get("Authorization")
        captured["user"] = request.headers.get("X-User-Email")
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "decision": "allow",
                "reason": "policy_match",
                "destination": "/compras/",
            },
        )

    client = SecurityAIClient(
        settings("shadow"),
        transport=httpx.MockTransport(handler),
    )
    decision = client.authorize(
        portal_codigo="COMPRAS",
        recurso="/compras/",
        accion="abrir",
        identity={"id": 7, "correo": "buyer@example.com"},
    )
    assert decision.allowed is True
    assert decision.reason == "policy_match"
    assert decision.destination == "/compras/"
    assert captured == {
        "method": "POST",
        "path": "/api/security/authorize",
        "service": "plataforma-corporativa",
        "authorization": "Bearer service-token",
        "user": "buyer@example.com",
        "body": {
            "portal_codigo": "COMPRAS",
            "recurso": "/compras/",
            "accion": "abrir",
        },
    }


def test_remote_error_raises_unavailable() -> None:
    client = SecurityAIClient(
        settings("enforced"),
        transport=httpx.MockTransport(
            lambda request: httpx.Response(503, json={"error": "offline"})
        ),
    )
    with pytest.raises(SecurityAIUnavailable):
        client.authorize(
            portal_codigo="ACCESOS",
            recurso="/accesos/",
            accion="abrir",
            identity={"id": 1, "correo": "admin@example.com"},
        )
