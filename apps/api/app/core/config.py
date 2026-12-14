"""Application settings.

Single source of truth for configuration. Secrets arrive via environment
variables only (see `.env.example`); nothing secret is ever given a default.
Mock mode is the default so the whole system runs with zero API keys and
zero spend (DECISIONS.md, 2026-12-15).
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FINSIGHT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Deployment / runtime
    env: str = "development"
    single_user_mode: bool = True

    # Single-user dev identity (DECISIONS.md 2026-12-15): get-or-created on
    # first use. Real authentication replaces this without schema changes —
    # the users table already carries a nullable hashed_password column.
    dev_user_email: str = "dev@finsight.local"
    dev_user_name: str = "Dev User"

    # Providers: "mock" is deterministic and free; "gemini" is live (Stage 1+).
    # Adding a provider means adding one implementation behind the interface
    # in app/infra — never branching domain logic on provider names.
    llm_provider: str = "mock"
    embedding_provider: str = "mock"
    vlm_provider: str = "mock"
    ocr_provider: str = "mock"
    reranker_provider: str = "mock"

    # Secrets (env-only, no defaults). Empty in mock mode.
    gemini_api_key: str = ""
    anthropic_api_key: str = ""

    # Spend ceilings (DECISIONS.md: minimal usage, configurable limits).
    max_tokens_per_run: int = 200_000
    max_calls_per_document: int = 50
    daily_cost_limit_usd_est: float = 5.0

    # Infrastructure
    database_url: str = "postgresql+asyncpg://finsight:finsight@localhost:5432/finsight"
    qdrant_url: str = "http://localhost:6333"
    upload_dir: str = "./uploads"

    # Worker (job queue lands in Stage 1 Prompt 3; polling cadence defined now)
    worker_poll_seconds: float = 2.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
