"""The one interface every model call goes through. Tests use FakeClient, never a real model."""

from typing import Literal, Protocol

from pydantic import BaseModel

from arena.session.state import Turn

ProviderErrorKind = Literal["auth", "rate_limit", "timeout", "other"]

# Fixed, key-free texts. The raw provider message is NEVER copied (it can echo the key).
_MESSAGES: dict[str, str] = {
    "auth": "The model provider rejected the API key.",
    "rate_limit": "The model provider is rate limiting this key.",
    "timeout": "The model provider took too long to answer.",
    "other": "The model provider failed.",
}


class ProviderError(Exception):
    def __init__(self, kind: ProviderErrorKind) -> None:
        super().__init__(_MESSAGES[kind])
        self.kind: ProviderErrorKind = kind


class LLMResult(BaseModel):
    text: str
    model: str
    tokens_in: int | None = None
    tokens_out: int | None = None
    latency_ms: int


class LLMClient(Protocol):
    async def chat(
        self,
        *,
        system: str,
        messages: list[Turn],
        max_tokens: int,
        json_schema: type[BaseModel] | None = None,
    ) -> LLMResult: ...
