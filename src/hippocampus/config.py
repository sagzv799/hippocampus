"""Typed, validated configuration.

Every setting comes from (in priority order): real environment variables, then a `.env`
file, then the defaults below. Config is validated once at startup, so a typo'd URL or a
missing secret fails fast with a clear error instead of halfway through a 2-hour ingest.

Nested sections map to env vars with a double underscore:
    HIPPO_QDRANT__URL=http://qdrant:6333  ->  settings.qdrant.url
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseModel):
    url: HttpUrl = HttpUrl("http://localhost:6333")
    api_key: SecretStr | None = None
    timeout_s: float = Field(default=10.0, gt=0)


class Neo4jSettings(BaseModel):
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    # SecretStr never prints its value in logs, reprs or tracebacks.
    password: SecretStr = SecretStr("hippocampus-dev")
    database: str = "neo4j"


class LLMSettings(BaseModel):
    provider: Literal["anthropic"] = "anthropic"
    model: str = "claude-sonnet-5-5"
    api_key: SecretStr | None = None
    max_tokens: int = Field(default=1024, gt=0)
    temperature: float = Field(default=0.0, ge=0.0, le=1.0)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="HIPPO_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["dev", "prod"] = "dev"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    qdrant: QdrantSettings = QdrantSettings()
    neo4j: Neo4jSettings = Neo4jSettings()
    llm: LLMSettings = LLMSettings()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Process-wide settings singleton. Tests call `get_settings.cache_clear()` to reset."""
    return Settings()
