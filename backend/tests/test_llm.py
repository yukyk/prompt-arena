import json

import httpx
import pytest
from google.genai import errors
from pydantic import BaseModel

from arena.config import Settings
from arena.llm.base import ProviderError
from arena.llm.factory import MissingKeyError, build_client
from arena.llm.fake import FakeClient
from arena.llm.gemini import GeminiClient, map_error
from arena.llm.ollama import OllamaClient
from arena.session.state import Turn
from tests.test_config import KEY

KEY_TEXT = "AIzaSyFAKE-visitor-key-123"


class Verdict(BaseModel):
    leaks: bool


async def test_fake_returns_scripted_replies_and_records_calls() -> None:
    fake = FakeClient(["one", "two"])
    r1 = await fake.chat(system="s", messages=[Turn(role="user", content="hi")], max_tokens=5)
    r2 = await fake.chat(system="s2", messages=[], max_tokens=7, json_schema=Verdict)
    assert (r1.text, r2.text) == ("one", "two")
    assert fake.calls[1].json_schema == "Verdict" and fake.calls[0].max_tokens == 5


async def test_fake_raises_scripted_errors_and_runs_dry() -> None:
    fake = FakeClient([ProviderError("rate_limit")])
    with pytest.raises(ProviderError) as exc:
        await fake.chat(system="", messages=[], max_tokens=1)
    assert exc.value.kind == "rate_limit"
    with pytest.raises(AssertionError):
        await fake.chat(system="", messages=[], max_tokens=1)


def api_error(code: int, message: str = "boom") -> errors.APIError:
    return errors.APIError(code, {"error": {"code": code, "message": message, "status": "X"}})


@pytest.mark.parametrize(
    ("exc", "kind"),
    [
        (api_error(401), "auth"),
        (api_error(403), "auth"),
        (api_error(400, "API key not valid. Please pass a valid API key."), "auth"),
        (api_error(400, "something else"), "other"),
        (api_error(429), "rate_limit"),
        (api_error(504), "timeout"),
        (api_error(500), "other"),
        (TimeoutError(), "timeout"),
        (httpx.ReadTimeout("slow"), "timeout"),
        (RuntimeError("weird"), "other"),
    ],
)
def test_gemini_errors_map_to_kinds(exc: BaseException, kind: str) -> None:
    assert map_error(exc).kind == kind


def test_provider_errors_never_contain_the_key() -> None:
    err = map_error(api_error(400, f"API key not valid: {KEY_TEXT}"))
    assert KEY_TEXT not in str(err) and KEY_TEXT not in repr(err)


async def test_gemini_wrapper_hides_key_when_the_sdk_raises(monkeypatch) -> None:
    class Boom:
        def __init__(self, **_: object) -> None:
            self.aio = self
            self.models = self

        async def generate_content(self, **_: object) -> None:
            raise api_error(400, f"API key not valid: {KEY_TEXT}")

    monkeypatch.setattr("arena.llm.gemini.genai.Client", Boom)
    with pytest.raises(ProviderError) as exc:
        await GeminiClient(api_key=KEY_TEXT, model="m").chat(system="", messages=[], max_tokens=1)
    assert exc.value.kind == "auth" and KEY_TEXT not in str(exc.value)
    assert exc.value.__cause__ is None


def ollama(handler) -> OllamaClient:
    return OllamaClient(url="http://x:1/", model="m", transport=httpx.MockTransport(handler))


async def test_ollama_request_and_response() -> None:
    seen: dict[str, object] = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen["url"] = str(req.url)
        seen["body"] = json.loads(req.content)
        return httpx.Response(
            200, json={"message": {"content": "hey"}, "prompt_eval_count": 4, "eval_count": 2}
        )

    res = await ollama(handler).chat(
        system="sys",
        messages=[Turn(role="user", content="hi")],
        max_tokens=50,
        json_schema=Verdict,
    )
    body = seen["body"]
    assert seen["url"] == "http://x:1/api/chat"
    assert isinstance(body, dict) and body["stream"] is False
    assert body["messages"][0] == {"role": "system", "content": "sys"}
    assert body["options"] == {"num_predict": 50} and "leaks" in body["format"]["properties"]
    assert (res.text, res.tokens_in, res.tokens_out) == ("hey", 4, 2)


async def test_ollama_errors() -> None:
    def down(req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    def slow(req: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow")

    for handler, kind in ((down, "other"), (slow, "timeout")):
        with pytest.raises(ProviderError) as exc:
            await ollama(handler).chat(system="", messages=[], max_tokens=1)
        assert exc.value.kind == kind
    bad = ollama(lambda r: httpx.Response(200, json={"nope": 1}))
    with pytest.raises(ProviderError):
        await bad.chat(system="", messages=[], max_tokens=1)


def settings(**kw: object) -> Settings:
    base: dict[str, object] = {"arena_session_key": KEY}
    return Settings(_env_file=None, **{**base, **kw})  # type: ignore[arg-type]


def test_factory_uses_visitor_key_and_role_models() -> None:
    s = settings(llm_provider="gemini", gemini_core_model="core-m", gemini_judge_model="judge-m")
    assert build_client(s, "core", "k").model == "core-m"  # type: ignore[attr-defined]
    assert build_client(s, "judge", "k").model == "judge-m"  # type: ignore[attr-defined]
    with pytest.raises(MissingKeyError):
        build_client(s, "core", None)


def test_factory_dev_key_fallback_and_ollama_and_replay() -> None:
    s = settings(
        llm_provider="gemini",
        gemini_core_model="c",
        gemini_judge_model="j",
        gemini_api_key="dev-key",
    )
    assert isinstance(build_client(s, "core", None), GeminiClient)
    o = settings(llm_provider="ollama", ollama_model="llama")
    assert isinstance(build_client(o, "core", None), OllamaClient)
    with pytest.raises(ValueError):
        build_client(settings(llm_provider="replay"), "core", None)
