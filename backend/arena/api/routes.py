import os
from pathlib import Path

from fastapi import APIRouter

from arena.api.schemas import HealthResponse

router = APIRouter()

RECORDINGS = Path(__file__).resolve().parent.parent / "demo" / "recordings.json"


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    # Provider comes straight from the env until config.py (Day 1, item 4) replaces this.
    return HealthResponse(
        ok=True,
        provider=os.environ.get("LLM_PROVIDER", "gemini"),
        demo_available=RECORDINGS.exists(),
    )
