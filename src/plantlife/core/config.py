"""
Central configuration using Pydantic Settings v2.
Loads from environment variables and .env file.
All secrets and connection strings live here (never hard-coded).
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, PostgresDsn, AnyUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "plantlife"
    app_env: str = Field(default="development", pattern="^(development|staging|production)$")
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")

    # service
    service_name: str = "plantlife"
    host: str = "0.0.0.0"
    port: int = 8130

    # Postgres (SQLAlchemy 2.0 + psycopg + PostGIS + pgvector)
    database_url: PostgresDsn = Field(
        default="postgresql+psycopg://plantlife:plantlife@localhost:5435/plantlife"
    )

    # Neo4j
    neo4j_uri: AnyUrl = Field(default="bolt://localhost:7688")
    neo4j_user: str = "neo4j"
    neo4j_password: str = Field(default="plantlife123", repr=False)
    neo4j_database: str = "neo4j"

    # Media storage (local-first)
    media_root: Path = Field(default=Path("./data/media"))

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance (safe for dependency injection)."""
    return Settings()


# Convenience for quick access in scripts / notebooks
settings = get_settings()
