import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings

REQUIRED_ENV_VARS = (
    "DATABASE_URL",
    "READ_ONLY_DATABASE_URL",
    "UNEARTH_MASTER_KEY",
    "JWT_SECRET",
)


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()


@pytest.mark.parametrize("name", REQUIRED_ENV_VARS)
def test_settings_requires_secrets(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    for required in REQUIRED_ENV_VARS:
        monkeypatch.delenv(required, raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_short_master_key_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    for required in REQUIRED_ENV_VARS:
        monkeypatch.delenv(required, raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://unearth:unearth@localhost:5433/unearth")
    monkeypatch.setenv(
        "READ_ONLY_DATABASE_URL", "postgresql+psycopg://unearth_ro:unearth_ro@localhost:5433/legacy_demo"
    )
    monkeypatch.setenv("UNEARTH_MASTER_KEY", "too-short")
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-0123456789-abcdef")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_cors_origins_parses_json_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", '["http://localhost:5173"]')
    settings = Settings(_env_file=None)
    assert settings.cors_origins == ["http://localhost:5173"]
