from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from shared.config.settings import PlatformSettings


class SecurityAIUnavailable(RuntimeError):
    """Raised when an enforced SECURITY-AI decision cannot be obtained."""


@dataclass(frozen=True)
class SecurityAIDecision:
    allowed: bool
    reason: str
    destination: str | None = None
    raw: dict[str, Any] | None = None


class SecurityAIClient:
    def __init__(
        self,
        settings: PlatformSettings,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.settings = settings
        self.mode = settings.security_mode
        self.base_url = settings.security_base_url.rstrip("/")
        self.transport = transport

    @property
    def configured(self) -> bool:
        return bool(self.base_url)

    @property
    def active(self) -> bool:
        return self.mode in {"shadow", "enforced"} and self.configured

    def _headers(self, identity: dict[str, Any] | None = None) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "X-Service-Identity": self.settings.security_service_identity,
        }
        if self.settings.security_service_token:
            headers["Authorization"] = f"Bearer {self.settings.security_service_token}"
        if identity:
            if identity.get("id") is not None:
                headers["X-User-Id"] = str(identity["id"])
            if identity.get("correo"):
                headers["X-User-Email"] = str(identity["correo"])
        return headers

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base_url,
            timeout=self.settings.security_timeout_seconds,
            transport=self.transport,
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        identity: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not self.active:
            raise SecurityAIUnavailable("El cliente SECURITY-AI no esta habilitado.")
        try:
            with self._client() as client:
                response = client.request(
                    method,
                    path,
                    headers=self._headers(identity),
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise SecurityAIUnavailable(
                f"No se obtuvo una respuesta valida de SECURITY-AI: {exc}"
            ) from exc
        if not isinstance(body, dict):
            raise SecurityAIUnavailable("SECURITY-AI devolvio una respuesta con formato invalido.")
        return body

    def context(self, identity: dict[str, Any]) -> dict[str, Any]:
        return self._request(
            "GET",
            self.settings.security_context_path,
            identity=identity,
        )

    def authorize(
        self,
        *,
        portal_codigo: str,
        recurso: str,
        accion: str,
        identity: dict[str, Any],
    ) -> SecurityAIDecision:
        body = self._request(
            "POST",
            self.settings.security_authorize_path,
            identity=identity,
            payload={
                "portal_codigo": portal_codigo,
                "recurso": recurso,
                "accion": accion,
            },
        )
        decision = str(body.get("decision") or body.get("resultado") or "").lower()
        allowed_value = body.get("allow")
        allowed = allowed_value is True if isinstance(allowed_value, bool) else decision == "allow"
        return SecurityAIDecision(
            allowed=allowed,
            reason=str(
                body.get("reason") or body.get("motivo") or ("allowed" if allowed else "denied")
            ),
            destination=(str(body["destination"]) if body.get("destination") is not None else None),
            raw=body,
        )
