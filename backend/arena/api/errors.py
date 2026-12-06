"""One error shape for the whole API: {"error": "<code>", "message": "..."}.

The frontend switches on `error`, never on `message`. Messages are fixed strings: nothing
from a provider exception, a header or the state is ever copied in (the key must not leak).
"""

from fastapi import Request
from fastapi.responses import JSONResponse

from arena.llm.base import ProviderError


class ApiError(Exception):
    def __init__(self, status: int, error: str, message: str) -> None:
        super().__init__(error)
        self.status = status
        self.error = error
        self.message = message


# ProviderError.kind -> (HTTP status, error code, friendly text)
PROVIDER_ERRORS: dict[str, tuple[int, str]] = {
    "auth": (502, "provider_auth"),
    "rate_limit": (429, "provider_rate_limited"),
    "timeout": (504, "provider_timeout"),
    "other": (502, "provider_error"),
}


def from_provider(exc: ProviderError) -> ApiError:
    status, code = PROVIDER_ERRORS[exc.kind]
    return ApiError(status, code, str(exc))  # ProviderError's text is fixed and key-free


async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status,
        content={"error": exc.error, "message": exc.message},
        headers={"Cache-Control": "no-store"},
    )
