import type {
  AttackResult,
  ApiErrorBody,
  HealthResponse,
  HintResponse,
  Mode,
  PublicLevel,
  StartResponse,
  StateResponse,
} from './types'

/** Thrown for any non-2xx. The UI switches on `code` (e.g. "session_expired"). */
export class ApiError extends Error {
  readonly code: string
  readonly status: number
  constructor(code: string, message: string, status: number) {
    super(message)
    this.code = code
    this.status = status
  }
}

async function call<T>(path: string, body?: unknown, apiKey?: string): Promise<T> {
  const headers: Record<string, string> = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (apiKey) headers['X-API-Key'] = apiKey // sent per request, never stored (security rule 1)
  let res: Response
  try {
    res = await fetch(`/api${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError('network', 'Cannot reach the server.', 0)
  }
  if (!res.ok) {
    const err = (await res.json().catch(() => null)) as Partial<ApiErrorBody> | null
    throw new ApiError(err?.error ?? 'unknown', err?.message ?? `Request failed (${res.status}).`, res.status)
  }
  return (await res.json()) as T
}

export const getHealth = () => call<HealthResponse>('/health')
export const getLevels = () => call<PublicLevel[]>('/levels')
export const newSession = (mode: Mode) => call<StateResponse>('/session', { mode })
export const startLevel = (id: number, state: string) =>
  call<StartResponse>(`/levels/${id}/start`, { state })
export const attack = (state: string, prompt: string, apiKey?: string) =>
  call<AttackResult>('/attack', { state, prompt }, apiKey)
export const getHint = (state: string) => call<HintResponse>('/hint', { state })
