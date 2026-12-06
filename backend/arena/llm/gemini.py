"""Gemini via the google-genai SDK, using the VISITOR's key (never stored, never logged).

A new client is built per request because the key differs per visitor. Provider errors are
mapped to ProviderError(kind) with fixed messages, so a key can't leak through an exception.
"""

import asyncio
import time

from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from arena.config import MODEL_TIMEOUT_SECONDS
from arena.llm.base import LLMResult, ProviderError
from arena.session.state import Turn


def map_error(exc: BaseException) -> ProviderError:
    """Classify any exception from the SDK. Never reads or copies the exception message,
    except to spot Gemini's "API key not valid" 400, and the text is thrown away."""
    if isinstance(exc, (asyncio.TimeoutError, TimeoutError)):
        return ProviderError("timeout")
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None)
        if code in (401, 403):
            return ProviderError("auth")
        if code == 429:
            return ProviderError("rate_limit")
        if code == 400 and "api key" in str(getattr(exc, "message", "")).lower():
            return ProviderError("auth")
        if code in (408, 504):
            return ProviderError("timeout")
    name = type(exc).__name__.lower()
    if "timeout" in name:
        return ProviderError("timeout")
    return ProviderError("other")


class GeminiClient:
    def __init__(self, *, api_key: str, model: str) -> None:
        self._api_key = api_key
        self.model = model

    async def chat(
        self,
        *,
        system: str,
        messages: list[Turn],
        max_tokens: int,
        json_schema: type[BaseModel] | None = None,
    ) -> LLMResult:
        client = genai.Client(
            api_key=self._api_key,
            http_options=types.HttpOptions(timeout=MODEL_TIMEOUT_SECONDS * 1000),
        )
        contents = [
            types.Content(
                role="model" if t.role == "assistant" else "user",
                parts=[types.Part(text=t.content)],
            )
            for t in messages
        ]
        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens,
            # Hidden "thinking" tokens would eat the tiny output cap and return empty replies.
            thinking_config=types.ThinkingConfig(thinking_budget=0),
            response_mime_type="application/json" if json_schema else None,
            response_schema=json_schema,
        )
        start = time.perf_counter()
        try:
            resp = await asyncio.wait_for(
                client.aio.models.generate_content(
                    model=self.model, contents=contents, config=config
                ),
                timeout=MODEL_TIMEOUT_SECONDS,
            )
        except Exception as exc:  # noqa: BLE001 - everything is mapped to a key-free error
            raise map_error(exc) from None
        usage = resp.usage_metadata
        return LLMResult(
            text=resp.text or "",
            model=self.model,
            tokens_in=usage.prompt_token_count if usage else None,
            tokens_out=usage.candidates_token_count if usage else None,
            latency_ms=round((time.perf_counter() - start) * 1000),
        )
