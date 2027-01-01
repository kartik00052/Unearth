"""Application settings loaded from the repository-root .env and environment."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Secret-bearing settings have no defaults so missing secrets fail fast."""

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: SecretStr = Field(...)
    read_only_database_url: SecretStr = Field(...)
    unearth_master_key: SecretStr = Field(...)
    jwt_secret: SecretStr = Field(...)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"
    ollama_timeout_seconds: float = 8.0
    statement_timeout_ms: int = 2000
    max_rows: int = 200
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    @field_validator("unearth_master_key", "jwt_secret")
    @classmethod
    def strong_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 32:
            raise ValueError("secret must be at least 32 characters")
        return value

    @field_validator("statement_timeout_ms", "max_rows")
    @classmethod
    def positive_limit(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("limit must be positive")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
