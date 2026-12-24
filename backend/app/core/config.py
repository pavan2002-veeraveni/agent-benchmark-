from functools import lru_cache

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


@lru_cache
def get_settings() -> Settings:
    return Settings()
