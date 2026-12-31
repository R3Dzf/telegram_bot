from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str = "000000:TEST_TOKEN"
    admin_ids: List[int] = []
    database_url: str = "sqlite+aiosqlite:///./data/bot.db"
    default_lang: str = "ar"
    log_level: str = "INFO"
    mini_app_url: str = ""
    webhook_url: str = ""
    webhook_secret: str = "taskora_webhook_secret_2026"
    port: int = 8080

    @field_validator("admin_ids", mode="before")
    @classmethod
    def parse_admin_ids(cls, value: object) -> List[int]:
        if isinstance(value, list):
            return [int(v) for v in value]
        if isinstance(value, int):
            return [value]
        if isinstance(value, str):
            parts = [p.strip() for p in value.split(",") if p.strip()]
            return [int(p) for p in parts]
        return []

    @field_validator("default_lang")
    @classmethod
    def validate_default_lang(cls, value: str) -> str:
        val = (value or "ar").strip().lower()
        return val if val in {"ar", "en", "fr"} else "ar"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
