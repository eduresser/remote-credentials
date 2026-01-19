"""Pydantic models for remote_credentials."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class TokenResponse(BaseModel):
    """Response model for token fetch operations."""

    model_config = ConfigDict(extra="ignore")

    access_token: str
    exp: float | None = None

    @field_validator("exp", mode="before")
    @classmethod
    def convert_exp_to_float(cls, v: Any) -> float | None:
        if v is None:
            return None
        return float(v)


class CacheSettings(BaseSettings):
    """Settings for token cache, loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="TOKEN_CACHE_",
        extra="ignore",
    )

    db: str = Field(
        default=":memory:",
        description="Path to SQLite database file or ':memory:' for in-memory",
    )
