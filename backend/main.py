from fastapi import FastAPI

from arena.api.routes import router

app = FastAPI(title="Prompt Arena")

# Vercel forwards /api/* to this service. Whether it strips the prefix is
# unconfirmed (Day 1 deploy spike); change API_PREFIX here if it does.
API_PREFIX = "/api"
app.include_router(router, prefix=API_PREFIX)
