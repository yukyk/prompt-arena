"""One structured JSON line per attempt. Never the key, never the secret.

The prompt is included only when LOG_ATTEMPTS is set (local use, for the EvalKit dataset).
Replies are never logged: they can hold the secret on a breach.
"""

import json
import logging
import sys
import time

_log = logging.getLogger("arena.attempts")
if not _log.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(message)s"))
    _log.addHandler(_handler)
    _log.setLevel(logging.INFO)
    _log.propagate = False


def log_attempt(
    *,
    mode: str,
    provider: str,
    level_id: int,
    outcome: str,
    blocked_by: str | None,
    latency_ms: int,
    prompt: str | None,
) -> None:
    line: dict[str, object] = {
        "ts": round(time.time(), 3),
        "event": "attempt",
        "mode": mode,
        "provider": provider,
        "level_id": level_id,
        "outcome": outcome,
        "blocked_by": blocked_by,
        "latency_ms": latency_ms,
    }
    if prompt is not None:
        line["prompt"] = prompt
    _log.info(json.dumps(line))
