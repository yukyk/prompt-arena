from pathlib import Path

from fastapi import APIRouter

from arena.api.schemas import HealthResponse
from arena.config import get_settings

router = APIRouter()

RECORDINGS = Path(__file__).resolve().parent.parent / "demo" / "recordings.json"


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        ok=True,
        provider=get_settings().llm_provider,
        demo_available=RECORDINGS.exists(),
    )
