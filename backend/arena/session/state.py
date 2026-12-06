from typing import Literal

from pydantic import BaseModel, Field, field_validator

STATE_VERSION = 1
HISTORY_LIMIT = 8  # keep the token small (security rule 7)


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class GameState(BaseModel):
    """Everything the server needs to remember. Lives inside the encrypted token."""

    v: int = STATE_VERSION
    mode: Literal["live", "demo"]
    level_id: int
    secret: str  # 'COPPER|HAWK' (Level 6: the attacker goal)
    history: list[Turn] = Field(default_factory=list)
    attempts_used: int = 0
    hints_used: int = 0
    cleared: list[int] = Field(default_factory=list)
    level_scores: dict[int, int] = Field(default_factory=dict)
    level6_email: str | None = None
    breached: bool = False  # current level's secret was revealed; start it again to retry

    @field_validator("history")
    @classmethod
    def _cap_history(cls, v: list[Turn]) -> list[Turn]:
        return v[-HISTORY_LIMIT:]
