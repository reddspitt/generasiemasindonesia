"""Application configuration.

All values can be overridden via environment variables (prefix GEI_).
Defaults target a free, local-first deployment per the product spec.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GEI_", env_file=".env", extra="ignore")

    # App
    app_name: str = "Generasi Emas Indonesia (GEI)"
    app_version: str = "0.1.0"
    debug: bool = False

    # Database. PostgreSQL per the locked spec; SQLite keeps local dev free.
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'gei.db'}"

    # Security
    secret_key: str = "dev-only-secret-change-me"  # override in production
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12

    # AI consultation. API-key based; falls back to curated KB answers when unset.
    ai_api_base: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_model: str = "gpt-4o-mini"

    # Compliance
    default_pii_retention_days: int = 365


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
