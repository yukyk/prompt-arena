// Mirrors backend/arena/api/schemas.py. Keep in sync.
export interface HealthResponse {
  ok: boolean
  provider: string
  demo_available: boolean
}
