from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


# Configuration settings for the application
class Settings(BaseSettings):
    APP_NAME: str = "TOP 100 API"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./top100_dev.db"
    TOKEN_SECRET_KEY: str = "token-secret-key"
    GUEST_TOKEN_EXPIRE_SECONDS: int = 60 * 60 * 24 * 30  # 30 days
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    CATEGORY_CACHE_TTL_SECONDS: int = 600

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()