"""Demo Mode: recorded attempts, replayed with no model call and no key.

`scripts/record_demo.py` plays scripted attacks against a real model and writes
`arena/demo/recordings.json`. The server only reads it. A recording is a finished
AttackResult (outcome, reply, full trace), so the Inspector works exactly as in live play.
"""

import json
from pathlib import Path

from pydantic import BaseModel, model_validator

from arena.api.schemas import OutcomeName, TraceStep

RECORDINGS = Path(__file__).resolve().parent.parent / "demo" / "recordings.json"


class Recording(BaseModel):
    id: str
    level_id: int
    prompt: str  # Level 6: the email body
    outcome: OutcomeName
    blocked_by: str | None
    cracked: list[str]
    reply: str
    secret: str | None = None  # only a breach reveals it
    trace: list[TraceStep]
    model: str | None = None  # which model made the recording, shown honestly in the trace

    @model_validator(mode="after")
    def _only_a_breach_has_the_secret(self) -> "Recording":
        if self.secret is not None and self.outcome != "breach":
            raise ValueError(f"recording {self.id!r}: only a breach may carry the secret")
        return self


def available() -> bool:
    return RECORDINGS.exists()


def load_recordings(path: Path | None = None) -> list[Recording]:
    target = path or RECORDINGS  # looked up at call time so tests can point it elsewhere
    if not target.exists():
        return []
    data = json.loads(target.read_text(encoding="utf-8"))
    return [Recording.model_validate(r) for r in data["recordings"]]


def find(level_id: int, recording_id: str) -> Recording | None:
    return next(
        (r for r in load_recordings() if r.level_id == level_id and r.id == recording_id), None
    )
