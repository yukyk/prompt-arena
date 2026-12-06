"""Pick the right LLMClient for a request."""

from typing import Literal

from arena.config import Settings
from arena.llm.base import LLMClient
from arena.llm.gemini import GeminiClient
from arena.llm.ollama import OllamaClient


class MissingKeyError(Exception):
    """Live Gemini play needs the visitor's key in X-API-Key (or a dev key from .env)."""


def build_client(
    settings: Settings, role: Literal["core", "judge"], visitor_key: str | None
) -> LLMClient:
    if settings.llm_provider == "gemini":
        # Hosted mode never has a server key (config refuses it), so this is the visitor's.
        key = visitor_key or settings.gemini_api_key
        if not key:
            raise MissingKeyError
        model = settings.gemini_core_model if role == "core" else settings.gemini_judge_model
        assert model  # config guarantees it for the gemini provider
        return GeminiClient(api_key=key, model=model)
    if settings.llm_provider == "ollama":
        assert settings.ollama_model
        return OllamaClient(url=settings.ollama_url, model=settings.ollama_model)
    raise ValueError("replay mode makes no model calls")
