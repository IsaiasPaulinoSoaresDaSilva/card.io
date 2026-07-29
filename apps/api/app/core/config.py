"""Application configuration loaded from environment variables.

All secrets and connection strings MUST come from the environment. Defaults are
provided only for local Docker development and are intentionally non-production.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- App ---
    app_name: str = "card.io API"
    environment: str = Field(default="development")
    debug: bool = Field(default=True)
    api_v1_prefix: str = "/api/v1"

    # --- Security ---
    # Override in production. Generate with: openssl rand -hex 32
    secret_key: str = Field(default="dev-insecure-change-me")
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    jwt_algorithm: str = "HS256"

    # --- CORS ---
    cors_origins: list[str] = Field(default=["http://localhost:3000"])

    # --- Database ---
    database_url: str = Field(
        default="postgresql+psycopg://cardio:cardio@postgres:5432/cardio"
    )

    # --- Redis / Celery ---
    redis_url: str = Field(default="redis://redis:6379/0")
    celery_broker_url: str = Field(default="redis://redis:6379/1")
    celery_result_backend: str = Field(default="redis://redis:6379/2")

    # --- Object storage (MinIO / S3) ---
    s3_endpoint_url: str | None = Field(default="http://minio:9000")
    # Browser-reachable endpoint used ONLY to sign presigned URLs handed to the
    # frontend. Inside Docker the API talks to "minio" but the browser cannot
    # resolve that host, so presigned URLs must point at localhost.
    s3_public_endpoint_url: str = Field(default="http://localhost:9000")
    s3_access_key: str = Field(default="minioadmin")
    s3_secret_key: str = Field(default="minioadmin")
    s3_bucket_dicom: str = Field(default="cardio-dicom")
    s3_bucket_thumbnails: str = Field(default="cardio-thumbnails")
    s3_region: str = Field(default="us-east-1")

    # --- Seed / bootstrap ---
    seed_admin_email: str = Field(default="admin@cardio.local")
    seed_admin_password: str = Field(default="ChangeMe123!")

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
