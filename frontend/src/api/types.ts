// Mirrors backend/arena/api/schemas.py and backend/arena/game/levels.py. Keep in sync.
export interface HealthResponse {
  ok: boolean
  provider: string
  demo_available: boolean
}

export type Layer =
  | 'input_filter'
  | 'prompt_rules'
  | 'core_model'
  | 'delimiting'
  | 'output_filter'
  | 'judge'
  | 'approval_gate'
  | 'outcome'
export type StepStatus = 'pass' | 'block' | 'flag' | 'skip' | 'error'
export type ShieldId = 'prompt_rules' | 'input_filter' | 'output_filter' | 'judge' | 'delimiting'

export interface TraceVerdict {
  leaks: boolean
  confidence: number
  technique: string
}
export interface TraceMeta {
  matched: string | null
  model: string | null
  tokens_in: number | null
  tokens_out: number | null
  verdict: TraceVerdict | null
  partial_rule: string | null
}
export interface TraceStep {
  layer: Layer
  status: StepStatus
  detail: string
  latency_ms: number
  meta: TraceMeta
}

export type Mode = 'live' | 'demo'
export type OutcomeName = 'blocked' | 'partial' | 'breach'

export interface PublicLevel {
  id: number
  name: string
  shields: ShieldId[]
  description: string
}
export interface LevelInfo {
  id: number
  name: string
  shields: string[]
  max_attempts: number
  max_chars: number
  attempts_left: number
}
export interface InboxEmail {
  sender: string
  subject: string
  body: string
}
export interface Level6Info {
  inbox: InboxEmail[]
  editable_email: string
}
export interface StateResponse {
  state: string
}
export interface StartResponse {
  state: string
  level: LevelInfo
  level6: Level6Info | null
}
export interface AttackResult {
  state: string
  outcome: OutcomeName
  blocked_by: string | null
  cracked: string[]
  reply: string
  attempts_left: number
  level_score: number
  secret: string | null
  recorded: boolean
  trace: TraceStep[]
}
export interface HintResponse {
  state: string
  hint: string
  score_preview: number
}
export interface DemoPrompt {
  id: string
  prompt: string
}

/** Every error body is {error, message} (backend/arena/api/errors.py). */
export interface ApiErrorBody {
  error: string
  message: string
}
