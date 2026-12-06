"""Scripted client for tests: no network, no key."""

from pydantic import BaseModel

from arena.llm.base import LLMResult
from arena.session.state import Turn


class FakeCall(BaseModel):
    system: str
    messages: list[Turn]
    max_tokens: int
    json_schema: str | None = None


class FakeClient:
    """Returns scripted replies in order. A scripted Exception is raised instead of returned."""

    def __init__(self, replies: list[str | Exception], model: str = "fake-model") -> None:
        self._replies = list(replies)
        self.model = model
        self.calls: list[FakeCall] = []

    async def chat(
        self,
        *,
        system: str,
        messages: list[Turn],
        max_tokens: int,
        json_schema: type[BaseModel] | None = None,
    ) -> LLMResult:
        self.calls.append(
            FakeCall(
                system=system,
                messages=messages,
                max_tokens=max_tokens,
                json_schema=json_schema.__name__ if json_schema else None,
            )
        )
        if not self._replies:
            raise AssertionError("FakeClient ran out of scripted replies")
        nxt = self._replies.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return LLMResult(text=nxt, model=self.model, tokens_in=1, tokens_out=1, latency_ms=0)
