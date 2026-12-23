from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

DENIED = "DENEGADO"
READ_ONLY = "SOLO_LECTURA"
ALLOWED = "PERMITIDO"


@dataclass(frozen=True)
class PermissionResult:
    permission: str
    source: str

    @property
    def allowed(self) -> bool:
        return self.permission == ALLOWED


def _permission_values(
    value: str | Iterable[str] | None,
) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    return tuple(str(item) for item in value if item)


def resolve_permissions(
    user_permissions: str | Iterable[str] | None = None,
    group_permissions: str | Iterable[str] | None = None,
    role_permissions: str | Iterable[str] | None = None,
    default_permission: str = DENIED,
) -> PermissionResult:
    """Resolve effective permissions, with explicit deny winning globally."""

    sources = (
        ("user", _permission_values(user_permissions)),
        ("group", _permission_values(group_permissions)),
        ("role", _permission_values(role_permissions)),
    )
    for source, values in sources:
        if DENIED in values:
            return PermissionResult(DENIED, source)
    for source, values in sources:
        if ALLOWED in values:
            return PermissionResult(ALLOWED, source)
        if READ_ONLY in values:
            return PermissionResult(READ_ONLY, source)
    return PermissionResult(default_permission, "default")


def resolve_permission(
    user_permission: str | None = None,
    group_permission: str | None = None,
    role_permission: str | None = None,
    default_permission: str = DENIED,
) -> PermissionResult:
    return resolve_permissions(
        user_permissions=user_permission,
        group_permissions=group_permission,
        role_permissions=role_permission,
        default_permission=default_permission,
    )
