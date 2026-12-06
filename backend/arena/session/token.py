"""Stateless game state: a Fernet-encrypted token the browser carries back and forth.

Fernet = AES-128-CBC + HMAC-SHA256. Encryption hides the secret from the player; the HMAC means
they can't edit attempts or scores. Fernet embeds a timestamp, so the TTL check is built in.

Known, accepted weakness: replay. Resending an older token restores old attempts. Fixing it
needs server-side state (a nonce store), which this design deliberately avoids.
"""

import json
import time
from typing import Literal

from cryptography.fernet import Fernet, InvalidToken
from pydantic import ValidationError

from arena.session.state import STATE_VERSION, GameState


class SessionError(Exception):
    """Bad, expired, tampered or unknown-version token. The API maps all of these to 401."""

    def __init__(self, reason: Literal["invalid", "version", "malformed"]) -> None:
        super().__init__(reason)
        self.reason = reason


def encode_state(state: GameState, key: str, *, now: int | None = None) -> str:
    f = Fernet(key)
    data = state.model_dump_json().encode()
    token = f.encrypt(data) if now is None else f.encrypt_at_time(data, now)
    return token.decode()


def decode_state(token: str, key: str, ttl: int, *, now: int | None = None) -> GameState:
    f = Fernet(key)
    try:
        # Fernet can't tell "expired" from "tampered": both are InvalidToken.
        raw = f.decrypt_at_time(token.encode(), ttl, int(time.time()) if now is None else now)
    except InvalidToken:
        raise SessionError("invalid") from None
    try:
        payload = json.loads(raw)
    except ValueError:
        raise SessionError("malformed") from None
    if not isinstance(payload, dict) or payload.get("v") != STATE_VERSION:
        raise SessionError("version")
    try:
        return GameState.model_validate(payload)
    except ValidationError:
        raise SessionError("malformed") from None
