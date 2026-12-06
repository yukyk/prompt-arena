"""Best-effort per-instance rate limit. A speed bump, not a guarantee.

Serverless instances don't share memory, so each one counts separately. The visitor's own
key and quota are the real limit (CLAUDE.md security rule 9).
"""

import time
from collections import defaultdict, deque

from fastapi import Request

from arena.api.errors import ApiError

WINDOW_SECONDS = 60
MAX_REQUESTS = 30

_hits: dict[str, deque[float]] = defaultdict(deque)


def _client_id(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def check_rate_limit(request: Request) -> None:
    now = time.monotonic()
    q = _hits[_client_id(request)]
    while q and now - q[0] > WINDOW_SECONDS:
        q.popleft()
    if len(q) >= MAX_REQUESTS:
        raise ApiError(429, "rate_limited", "Too many attempts. Wait a moment and try again.")
    q.append(now)
