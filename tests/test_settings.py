from __future__ import annotations

from pathlib import Path

import pytest

import shared.config.settings as settings_module


def test_unreadable_dotenv_falls_back_to_process_environment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def deny_access(path: Path) -> dict[str, object]:
        raise PermissionError(path)

    monkeypatch.setattr(settings_module, "dotenv_values", deny_access)
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("SEED_DEMO_DATA", "false")

    settings = settings_module.load_settings(tmp_path)

    assert settings.app_env == "prod"
    assert settings.seed_demo_data is False
    assert settings.cookie_secure is True
