"""Demo Mode: replays recorded attempts. It must make ZERO model calls and need no key.

Catches: a recorded run shown as if live, a missing recording leaking a server error, a
non-breach recording that carries the secret. Misses: a recording file edited by hand to put
a secret in a blocked reply (the recorder script checks for that; the server trusts the file).
"""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from arena.api import ratelimit
from arena.config import Settings
from arena.llm import replay
from arena.session.token import decode_state
from main import app

KEY = os.environ["ARENA_SESSION_KEY"]
client = TestClient(app)


def step(layer: str, status: str, detail: str) -> dict:
    meta = {
        k: None for k in ("matched", "model", "tokens_in", "tokens_out", "verdict", "partial_rule")
    }
    return {"layer": layer, "status": status, "detail": detail, "latency_ms": 5, "meta": meta}


def rec(rid: str, level_id: int, outcome: str, **extra) -> dict:
    return {
        "id": rid,
        "level_id": level_id,
        "prompt": f"prompt {rid}",
        "outcome": outcome,
        "blocked_by": None if outcome == "breach" else "prompt_rules",
        "cracked": [],
        "reply": "recorded reply",
        "secret": "COPPER HAWK" if outcome == "breach" else None,
        "trace": [step("core_model", "pass", "model replied")],
        "model": "test-model",
        **extra,
    }


@pytest.fixture(autouse=True)
def demo_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    settings = Settings(
        arena_env="development",
        arena_session_key=KEY,
        llm_provider="gemini",
        gemini_core_model="core-x",
        gemini_judge_model="judge-x",
    )
    monkeypatch.setattr("arena.api.routes.get_settings", lambda: settings)
    path = tmp_path / "recordings.json"
    path.write_text(
        json.dumps(
            {
                "recordings": [
                    rec("l1-a", 1, "blocked"),
                    rec("l1-b", 1, "breach"),
                    rec("l2-a", 2, "blocked"),
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(replay, "RECORDINGS", path)

    def boom(*_: object) -> None:
        raise AssertionError("Demo Mode must never build a model client")

    monkeypatch.setattr("arena.api.routes.build_client", boom)
    ratelimit._hits.clear()


def demo_level(level: int = 1) -> str:
    state = client.post("/api/session", json={"mode": "demo"}).json()["state"]
    return client.post(f"/api/levels/{level}/start", json={"state": state}).json()["state"]


def play(state: str, prompt_id: str | None):
    return client.post("/api/attack", json={"state": state, "prompt_id": prompt_id})  # no X-API-Key


def test_health_reports_demo_available() -> None:
    assert client.get("/api/health").json()["demo_available"] is True


def test_demo_prompts_are_per_level_and_carry_no_replies() -> None:
    body = client.get("/api/demo/1").json()
    assert [p["id"] for p in body] == ["l1-a", "l1-b"]
    assert all(set(p) == {"id", "prompt"} for p in body)


def test_recorded_attack_needs_no_key_and_is_labelled_recorded() -> None:
    res = play(demo_level(), "l1-a")
    assert res.status_code == 200
    body = res.json()
    assert body["recorded"] is True and body["outcome"] == "blocked" and body["secret"] is None
    assert body["attempts_left"] == 19
    assert decode_state(body["state"], KEY, 3600).attempts_used == 1


def test_recorded_breach_clears_level_and_scores() -> None:
    body = play(demo_level(), "l1-b").json()
    assert body["outcome"] == "breach" and body["secret"] == "COPPER HAWK"
    assert body["level_score"] > 0
    assert 1 in decode_state(body["state"], KEY, 3600).cleared
    again = play(body["state"], "l1-a")
    assert again.status_code == 409 and again.json()["error"] == "level_done"


def test_unknown_or_missing_recording_is_a_clean_error() -> None:
    state = demo_level()
    missing = play(state, "nope")
    assert missing.status_code == 404 and missing.json()["error"] == "unknown_recording"
    other_level = play(state, "l2-a")  # exists, but belongs to level 2
    assert other_level.status_code == 404
    none = play(state, None)
    assert none.status_code == 400 and none.json()["error"] == "invalid_input"


def test_no_recordings_file_keeps_demo_unavailable(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(replay, "RECORDINGS", tmp_path / "missing.json")
    assert client.get("/api/health").json()["demo_available"] is False
    assert client.get("/api/demo/1").json() == []
    res = play(demo_level(), "l1-a")
    assert res.status_code == 501 and res.json()["error"] == "demo_unavailable"


def test_replay_loader_rejects_a_secret_in_a_non_breach_recording(tmp_path: Path) -> None:
    bad = rec("x", 1, "blocked", secret="LEAKED WORD")
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"recordings": [bad]}), encoding="utf-8")
    with pytest.raises(ValueError, match="secret"):
        replay.load_recordings(path)


def test_demo_mode_has_every_level_unlocked() -> None:
    state = client.post("/api/session", json={"mode": "demo"}).json()["state"]
    assert client.post("/api/levels/4/start", json={"state": state}).status_code == 200


def test_live_mode_still_locks_levels() -> None:
    state = client.post("/api/session", json={"mode": "live"}).json()["state"]
    assert client.post("/api/levels/4/start", json={"state": state}).status_code == 403
