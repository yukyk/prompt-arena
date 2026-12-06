"""List the Gemini models your key can call, to fill GEMINI_CORE_MODEL / GEMINI_JUDGE_MODEL.

Usage (from backend/):  uv run python scripts/list_models.py
Reads GEMINI_API_KEY from the environment or backend/.env. Local dev only.
"""

import os
import sys
from pathlib import Path

from google import genai
from pydantic_settings import BaseSettings, SettingsConfigDict


class _Key(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent / ".env", extra="ignore"
    )
    gemini_api_key: str | None = None


def main() -> int:
    key = os.environ.get("GEMINI_API_KEY") or _Key().gemini_api_key
    if not key:
        print("Set GEMINI_API_KEY in backend/.env (local dev only) or the environment.")
        return 1
    client = genai.Client(api_key=key)
    names = sorted(
        (m.name or "").removeprefix("models/")
        for m in client.models.list()
        if "generateContent" in (m.supported_actions or [])
    )
    print("\n".join(names))
    return 0


if __name__ == "__main__":
    sys.exit(main())
