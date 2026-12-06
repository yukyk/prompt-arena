from pydantic import BaseModel


class HealthResponse(BaseModel):
    ok: bool
    provider: str
    demo_available: bool
