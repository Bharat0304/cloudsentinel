"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve project root (.env may live at repo root or backend/)
_PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Runtime configuration for CloudSentinel backend and worker services."""

    model_config = SettingsConfigDict(
        env_file=(str(_PROJECT_ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "CloudSentinel"
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = (
        "postgresql+psycopg2://cloudsentinel:change-me@localhost:5432/cloudsentinel"
    )
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    API_WRITE_KEY: str = ""

    # AWS settings (optional in local fixture mode)
    AWS_REGION: str = "ap-south-1"
    AWS_PROFILE: str = ""
    SQS_QUEUE_URL: str = ""

    # Telegram alert settings (optional in local development)
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    ALERT_MIN_SEVERITY: str = "high"

    # Detection engine thresholds
    FAILED_LOGIN_THRESHOLD: int = 10
    FAILED_LOGIN_WINDOW_SECONDS: int = 300
    ACCESS_DENIED_THRESHOLD: int = 15
    ACCESS_DENIED_WINDOW_SECONDS: int = 300
    ALLOWED_AWS_REGIONS: List[str] = Field(
        default_factory=lambda: ["ap-south-1", "us-east-1"]
    )

    @property
    def is_development(self) -> bool:
        """Return True only when running in explicit local development mode."""
        return self.APP_ENV.lower() in {"development", "dev", "local", "test"}


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
