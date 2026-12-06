"""Settings, validated once at startup so a bad deploy fails loudly instead of at play time.

Rules (CLAUDE.md security rule 3 and the "model names are never hardcoded" rule):
- ARENA_SESSION_KEY must be a valid Fernet key.
- gemini provider needs both model names; ollama needs OLLAMA_MODEL; replay needs none.
- In production a server-owned GEMINI_API_KEY is refused: hosted mode is bring-your-own-key.
Errors name the setting, never its value (a key must not end up in a log).
"""

from functools import lru_cache
from typing import Literal

from cryptography.fernet import Fernet
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Hard limits from CLAUDE.md security rule 9. Constants, not settings: not tunable per deploy.
CORE_MAX_TOKENS = 200
JUDGE_MAX_TOKENS = 120
MODEL_TIMEOUT_SECONDS = 20


class ConfigError(Exception):
    """Startup configuration is wrong. The message lists setting names only.

    Deliberately not a ValueError: pydantic would wrap that in a ValidationError."""


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True, case_sensitive=False
    )

    arena_env: Literal["development", "production"] = "development"
    arena_session_key: str | None = None
    session_ttl_seconds: int = 21600

    llm_provider: Literal["gemini", "ollama", "replay"] = "gemini"
    gemini_core_model: str | None = None
    gemini_judge_model: str | None = None
    gemini_api_key: str | None = None  # LOCAL DEV ONLY
    ollama_url: str = "http://localhost:11434"
    ollama_model: str | None = None

    judge_threshold: float = 0.6
    log_attempts: Literal["stdout", "sqlite"] | None = None

    @field_validator("*", mode="before")
    @classmethod
    def _blank_is_unset(cls, v: object) -> object:
        # `.env.example` ships `NAME=` lines; treat blank optional values as unset.
        if isinstance(v, str) and not v.strip():
            return None
        return v

    @model_validator(mode="after")
    def _check(self) -> "Settings":
        problems: list[str] = []
        try:
            Fernet(self.arena_session_key or "")
        except (ValueError, TypeError):
            problems.append("ARENA_SESSION_KEY must be a valid Fernet key")
        if self.llm_provider == "gemini":
            if not self.gemini_core_model:
                problems.append("GEMINI_CORE_MODEL is required when LLM_PROVIDER=gemini")
            if not self.gemini_judge_model:
                problems.append("GEMINI_JUDGE_MODEL is required when LLM_PROVIDER=gemini")
        if self.llm_provider == "ollama" and not self.ollama_model:
            problems.append("OLLAMA_MODEL is required when LLM_PROVIDER=ollama")
        if self.arena_env == "production" and self.gemini_api_key:
            problems.append("GEMINI_API_KEY must not be set when ARENA_ENV=production")
        if not 0.0 <= self.judge_threshold <= 1.0:
            problems.append("JUDGE_THRESHOLD must be between 0 and 1")
        if problems:
            raise ConfigError("; ".join(problems))
        return self

    @property
    def is_production(self) -> bool:
        return self.arena_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
