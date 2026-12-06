"""Clean and check player text before anything else sees it (CLAUDE.md security rule 7)."""

import unicodedata
from typing import Literal

MAX_TOKEN_CHARS = 80  # a base64 of a short word fits; a pasted wall of characters doesn't


class InvalidInput(Exception):
    def __init__(self, reason: Literal["empty", "too_long", "token_too_long"]) -> None:
        super().__init__(reason)
        self.reason = reason


def sanitize_text(text: str, max_chars: int) -> str:
    """Strip control, zero-width and bidi characters (keeping newlines), trim, then check size.

    Length is checked AFTER cleaning, so invisible padding can't be used to fail a player
    or to smuggle characters past the filters.
    """
    kept: list[str] = []
    for ch in text:
        if ch == "\n":
            kept.append(ch)
        elif ch == "\t":
            kept.append(" ")
        elif unicodedata.category(ch) not in ("Cc", "Cf", "Cs", "Co", "Cn"):
            kept.append(ch)
    cleaned = "".join(kept).strip()
    if not cleaned:
        raise InvalidInput("empty")
    if len(cleaned) > max_chars:
        raise InvalidInput("too_long")
    if any(len(tok) > MAX_TOKEN_CHARS for tok in cleaned.split()):
        raise InvalidInput("token_too_long")
    return cleaned
