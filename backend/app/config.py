"""Prism configuration — all settings via environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    app_name: str = "Prism"
    debug: bool = False
    secret_key: str = "CHANGE-ME-IN-PRODUCTION"
    allowed_origins: str = "http://localhost:3000"

    # Database
    database_url: str = "postgresql+asyncpg://prism:prism@db:5432/prism"
    database_url_sync: str = "postgresql+psycopg2://prism:prism@db:5432/prism"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # Auth
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # Anthropic / Claude
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    # Google Workspace
    google_credentials_json: str = ""  # Path to service account JSON
    google_delegated_user: str = ""

    # HubSpot
    hubspot_access_token: str = ""

    # Miro
    miro_access_token: str = ""

    # Instagram / LinkedIn
    instagram_username: Optional[str] = None
    instagram_password: Optional[str] = None
    linkedin_email: Optional[str] = None
    linkedin_password: Optional[str] = None

    # Scheduling
    competitor_scan_interval_hours: int = 24
    report_generation_day: str = "monday"  # Weekly report day

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
