from pydantic_settings import BaseSettings
from typing import List
import secrets


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Audience Persona Builder"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/audience_persona"
    ASYNC_DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/audience_persona"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # External APIs
    YOUTUBE_CLIENT_ID: str = ""
    YOUTUBE_CLIENT_SECRET: str = ""
    YOUTUBE_REDIRECT_URI: str = "http://localhost:8000/api/v1/channels/connect/youtube/callback"

    TIKTOK_CLIENT_KEY: str = ""
    TIKTOK_CLIENT_SECRET: str = ""
    TIKTOK_REDIRECT_URI: str = "http://localhost:8000/api/v1/channels/connect/tiktok/callback"

    # Anthropic
    ANTHROPIC_API_KEY: str = ""

    # Subscription limits
    FREE_TIER_CHANNELS: int = 1
    FREE_TIER_PERSONAS: int = 3
    FREE_TIER_RECOMMENDATIONS: int = 5

    PRO_TIER_CHANNELS: int = 3
    PRO_TIER_PERSONAS: int = -1  # Unlimited
    PRO_TIER_RECOMMENDATIONS: int = 50

    AGENCY_TIER_CHANNELS: int = 10
    AGENCY_TIER_PERSONAS: int = -1  # Unlimited
    AGENCY_TIER_RECOMMENDATIONS: int = -1  # Unlimited

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
