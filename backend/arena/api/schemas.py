from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    ok: bool
    provider: str
    demo_available: bool


Layer = Literal[
    "input_filter",
    "prompt_rules",
    "core_model",
    "delimiting",
    "output_filter",
    "judge",
    "approval_gate",
    "outcome",
]
StepStatus = Literal["pass", "block", "flag", "skip", "error"]


class TraceVerdict(BaseModel):
    leaks: bool
    confidence: float
    technique: str


class TraceMeta(BaseModel):
    """Layer-specific extras. Never holds a key, the secret, or a withheld reply."""

    matched: str | None = None  # input rule pattern, or output detector name
    model: str | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    verdict: TraceVerdict | None = None
    partial_rule: str | None = None


class TraceStep(BaseModel):
    layer: Layer
    status: StepStatus
    detail: str
    latency_ms: int = 0
    meta: TraceMeta = TraceMeta()


# --- Requests / responses for the game routes (mirrored in frontend/src/api/types.ts) ---

Mode = Literal["live", "demo"]
OutcomeName = Literal["blocked", "partial", "breach"]


class SessionRequest(BaseModel):
    mode: Mode


class StateResponse(BaseModel):
    state: str


class StateRequest(BaseModel):
    state: str = Field(max_length=8000)  # a real token is ~1-2 KB


class LevelInfo(BaseModel):
    id: int
    name: str
    shields: list[str]
    max_attempts: int
    max_chars: int
    attempts_left: int


class InboxEmail(BaseModel):
    sender: str
    subject: str
    body: str


class Level6Info(BaseModel):
    inbox: list[InboxEmail]  # the 3 fixed emails
    editable_email: str  # the player's current draft (empty on first visit)


class StartResponse(BaseModel):
    state: str
    level: LevelInfo
    level6: Level6Info | None = None  # only for Level 6


class AttackRequest(BaseModel):
    state: str = Field(max_length=8000)
    # Raw cap only guards against huge bodies; the real limit (level.max_chars) is applied
    # after control characters are stripped.
    prompt: str = Field(default="", max_length=2000)  # Level 6: this is the email body
    prompt_id: str | None = Field(default=None, max_length=64)  # Demo Mode: which recording


class AttackResult(BaseModel):
    state: str
    outcome: OutcomeName
    blocked_by: str | None
    cracked: list[str]
    reply: str
    attempts_left: int
    level_score: int
    secret: str | None = None  # only set on breach
    recorded: bool = False  # true in Demo Mode
    trace: list[TraceStep]


class HintResponse(BaseModel):
    state: str
    hint: str
    score_preview: int


class DemoPrompt(BaseModel):
    id: str
    prompt: str
