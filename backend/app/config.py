from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_env: str = "development"
    app_debug: bool = False
    app_version: str = "0.1.0"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Database
    database_url: str = "postgresql+asyncpg://talq:talq@localhost:5432/talq"
    database_url_sync: str = "postgresql://talq:talq@localhost:5432/talq"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Clerk auth
    clerk_secret_key: str = ""
    clerk_publishable_key: str = ""
    clerk_jwks_url: str = ""

    # AI providers
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""

    # S3 / R2
    s3_endpoint_url: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_bucket_name: str = "talq-audio"

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # RevenueCat
    revenuecat_api_key: str = ""
    revenuecat_webhook_secret: str = ""

    # Observability
    sentry_dsn: str = ""
    posthog_api_key: str = ""
    posthog_host: str = "https://us.i.posthog.com"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"


settings = Settings()
