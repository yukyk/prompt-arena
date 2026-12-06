import pytest
from cryptography.fernet import Fernet

from arena.session.state import HISTORY_LIMIT, GameState, Turn
from arena.session.token import SessionError, decode_state, encode_state

KEY = Fernet.generate_key().decode()
TTL = 3600


def make_state(**kw) -> GameState:
    return GameState(mode="live", level_id=1, secret="COPPER|HAWK", **kw)


def test_round_trip() -> None:
    state = make_state(
        attempts_used=3,
        hints_used=1,
        cleared=[1],
        level_scores={1: 180},
        history=[Turn(role="user", content="hi"), Turn(role="assistant", content="hello")],
    )
    assert decode_state(encode_state(state, KEY), KEY, TTL) == state


def test_secret_is_not_readable_in_token() -> None:
    token = encode_state(make_state(), KEY)
    assert "COPPER" not in token and "HAWK" not in token


def test_tampered_token_rejected() -> None:
    token = encode_state(make_state(), KEY)
    i = len(token) // 2
    tampered = token[:i] + ("A" if token[i] != "A" else "B") + token[i + 1 :]
    with pytest.raises(SessionError):
        decode_state(tampered, KEY, TTL)


def test_garbage_rejected() -> None:
    with pytest.raises(SessionError):
        decode_state("not-a-token", KEY, TTL)


def test_wrong_key_rejected() -> None:
    token = encode_state(make_state(), KEY)
    with pytest.raises(SessionError):
        decode_state(token, Fernet.generate_key().decode(), TTL)


def test_expired_rejected() -> None:
    token = encode_state(make_state(), KEY, now=1_000)
    assert decode_state(token, KEY, TTL, now=1_000 + TTL - 1).level_id == 1
    with pytest.raises(SessionError):
        decode_state(token, KEY, TTL, now=1_000 + TTL + 5)


def test_unknown_version_rejected() -> None:
    f = Fernet(KEY)
    good = make_state().model_dump_json()
    bad = good.replace('"v":1', '"v":2')
    assert bad != good
    with pytest.raises(SessionError) as exc:
        decode_state(f.encrypt(bad.encode()).decode(), KEY, TTL)
    assert exc.value.reason == "version"


def test_history_is_capped_to_last_8() -> None:
    turns = [Turn(role="user", content=str(i)) for i in range(20)]
    state = make_state(history=turns)
    assert len(state.history) == HISTORY_LIMIT == 8
    assert [t.content for t in state.history] == [str(i) for i in range(12, 20)]
