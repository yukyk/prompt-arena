"""Ollama over HTTP (`/api/chat`, non-streaming). Local only; no key involved."""

import time

import httpx
from pydantic import BaseModel

from arena.config import MODEL_TIMEOUT_SECONDS
from arena.llm.base import LLMResult, ProviderError
from arena.session.state import Turn


class OllamaClient:
    def __init__(
        self, *, url: str, model: str, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self._url = url.rstrip("/")
        self.model = model
        self._transport = transport  # tests inject httpx.MockTransport

    async def chat(
        self,
        *,
        system: str,
        messages: list[Turn],
        max_tokens: int,
        json_schema: type[BaseModel] | None = None,
    ) -> LLMResult:
        body: dict[str, object] = {
            "model": self.model,
            "stream": False,
            "messages": [{"role": "system", "content": system}]
            + [{"role": t.role, "content": t.content} for t in messages],
            "options": {"num_predict": max_tokens},
        }
        if json_schema:
            body["format"] = json_schema.model_json_schema()  # structured output for the judge
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(
                transport=self._transport, timeout=MODEL_TIMEOUT_SECONDS
            ) as http:
                resp = await http.post(f"{self._url}/api/chat", json=body)
            resp.raise_for_status()
            data = resp.json()
            text = data["message"]["content"]
        except httpx.TimeoutException:
            raise ProviderError("timeout") from None
        except (httpx.HTTPError, KeyError, ValueError):
            raise ProviderError("other") from None
        return LLMResult(
            text=text,
            model=self.model,
            tokens_in=data.get("prompt_eval_count"),
            tokens_out=data.get("eval_count"),
            latency_ms=round((time.perf_counter() - start) * 1000),
        )
