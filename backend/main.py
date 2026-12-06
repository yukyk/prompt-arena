from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from arena.api.errors import ApiError, api_error_handler
from arena.api.routes import router
from arena.config import get_settings


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings()  # fail at boot, with a clear message, if the config is wrong
    yield


app = FastAPI(title="Prompt Arena", lifespan=lifespan)
app.add_exception_handler(ApiError, api_error_handler)  # type: ignore[arg-type]

# Vercel forwards /api/* to this service. Whether it strips the prefix is
# unconfirmed (Day 1 deploy spike); change API_PREFIX here if it does.
API_PREFIX = "/api"
app.include_router(router, prefix=API_PREFIX)
