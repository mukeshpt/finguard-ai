from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = Field(default="FinGuard AI", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    secret_key: str = Field(
        default="finguard-dev-only-secret-key-change-in-production-9f8e7d6c",
        alias="SECRET_KEY",
    )
    access_token_expire_minutes: int = Field(default=1440, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    cors_origins_raw: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
        alias="CORS_ORIGINS",
    )

    database_url: str = Field(
        default=f"sqlite:///{(BACKEND_DIR / 'finguard_ai.db').as_posix()}",
        alias="DATABASE_URL",
    )

    ai_provider: str = Field(default="auto", alias="AI_PROVIDER")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")

    search_provider: str = Field(default="local_rag", alias="SEARCH_PROVIDER")
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")
    allow_outbound_url_fetch: bool = Field(default=True, alias="ALLOW_OUTBOUND_URL_FETCH")

    max_upload_size_mb: int = Field(default=10, alias="MAX_UPLOAD_SIZE_MB")
    rate_limit_requests_per_minute: int = Field(default=90, alias="RATE_LIMIT_REQUESTS_PER_MINUTE")
    enable_demo_seed: bool = Field(default=True, alias="ENABLE_DEMO_SEED")

    model_config = SettingsConfigDict(
        env_file=[str(ROOT_DIR / ".env"), str(BACKEND_DIR / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def resolved_ai_provider(self) -> str:
        choice = self.ai_provider.lower().strip()
        if choice == "gemini" and self.gemini_api_key.strip():
            return "gemini"
        if choice == "openai" and self.openai_api_key.strip():
            return "openai"
        if choice == "auto":
            if self.gemini_api_key.strip():
                return "gemini"
            if self.openai_api_key.strip():
                return "openai"
        return "heuristic_rag"


@lru_cache
def get_settings() -> Settings:
    return Settings()
