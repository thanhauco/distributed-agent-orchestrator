from functools import lru_cache
from typing import Optional

from pydantic import Field, PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True
    )

    APP_NAME: str = "Distributed Agent System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Infrastructure
    DATABASE_URL: PostgresDsn = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/agent_system"
    )
    REDIS_URL: RedisDsn = Field(default="redis://localhost:6379/0")

    # Agent Settings
    HEARTBEAT_INTERVAL: int = 10  # seconds
    AGENT_TIMEOUT: int = 30  # seconds

    # API Settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "super-secret-key-for-dev-only"

    # Observability
    LOG_LEVEL: str = "INFO"
    OTEL_EXPORTER_OTLP_ENDPOINT: Optional[str] = None


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
