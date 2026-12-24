from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://agent:agent@localhost:5432/agentbench"
    auth_enabled: bool = True
    secret_key: str = ""
    admin_username: str = "admin"
    admin_password: str = ""
    cors_origins: str = "http://localhost:5173"
    rate_limit_per_minute: int = 30
    llm_max_runs: int = 200  # cap on paid executions in one benchmark

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, value: str) -> str:
        # Neon / Vercel Postgres URLs omit the driver suffix; SQLAlchemy needs +psycopg for psycopg v3.
        if value.startswith("postgres://"):
            return "postgresql+psycopg://" + value[len("postgres://"):]
        if value.startswith("postgresql://"):
            return "postgresql+psycopg://" + value[len("postgresql://"):]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
