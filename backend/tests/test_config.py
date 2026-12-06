import pytest
from cryptography.fernet import Fernet

from arena.config import ConfigError, Settings

KEY = Fernet.generate_key().decode()


def make(**kw: object) -> Settings:
    base: dict[str, object] = {"arena_session_key": KEY, "llm_provider": "replay"}
    return Settings(_env_file=None, **{**base, **kw})  # type: ignore[arg-type]


def test_replay_needs_no_models() -> None:
    s = make()
    assert s.llm_provider == "replay" and s.gemini_core_model is None


def test_gemini_requires_both_model_names() -> None:
    with pytest.raises(ConfigError, match="GEMINI_CORE_MODEL"):
        make(llm_provider="gemini", gemini_judge_model="j")
    with pytest.raises(ConfigError, match="GEMINI_JUDGE_MODEL"):
        make(llm_provider="gemini", gemini_core_model="c")
    s = make(llm_provider="gemini", gemini_core_model="c", gemini_judge_model="j")
    assert s.gemini_core_model == "c"


def test_ollama_requires_model() -> None:
    with pytest.raises(ConfigError, match="OLLAMA_MODEL"):
        make(llm_provider="ollama")
    assert make(llm_provider="ollama", ollama_model="m").ollama_model == "m"


def test_session_key_must_be_valid_fernet() -> None:
    with pytest.raises(ConfigError, match="ARENA_SESSION_KEY"):
        make(arena_session_key="")
    with pytest.raises(ConfigError, match="ARENA_SESSION_KEY"):
        make(arena_session_key="not-a-key")


def test_production_refuses_a_server_key() -> None:
    with pytest.raises(ConfigError, match="GEMINI_API_KEY"):
        make(arena_env="production", gemini_api_key="AIza-secret-value")
    assert make(arena_env="production").is_production


def test_errors_never_echo_values() -> None:
    with pytest.raises(Exception) as exc:
        make(arena_env="production", gemini_api_key="AIza-secret-value")
    assert "AIza-secret-value" not in str(exc.value)
    with pytest.raises(Exception) as exc2:
        make(arena_session_key="my-bad-key-123")
    assert "my-bad-key-123" not in str(exc2.value)


def test_blank_env_lines_count_as_unset() -> None:
    s = make(gemini_api_key="", log_attempts="", ollama_model="  ")
    assert s.gemini_api_key is None and s.log_attempts is None and s.ollama_model is None


def test_judge_threshold_range() -> None:
    with pytest.raises(ConfigError, match="JUDGE_THRESHOLD"):
        make(judge_threshold=1.5)
