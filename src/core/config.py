import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    DB_URL: str = os.getenv("DB_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/agent_system")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    LOG_LEVEL: str = "INFO"
    APP_NAME: str = "DistributedAgentOrchestrator"
    
    class Config:
        env_file = ".env"

settings = Settings()
