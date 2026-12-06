import { create } from 'zustand'
import * as api from '../api/client'
import { ApiError } from '../api/client'
import type {
  AttackResult,
  DemoPrompt,
  HealthResponse,
  Level6Info,
  LevelInfo,
  Mode,
  PublicLevel,
} from '../api/types'

interface GameStore {
  health: HealthResponse | null
  levels: PublicLevel[]
  mode: Mode
  token: string | null // opaque encrypted session state: the server owns its contents
  level: LevelInfo | null
  level6: Level6Info | null
  cleared: number[]
  result: AttackResult | null
  demoPrompts: DemoPrompt[] // recorded attacks for the current level (Demo Mode only)
  lastAttack: string | null // what the player sent, to show next to the reply
  hint: string | null
  apiKey: string // memory only by default (security rule 2)
  rememberKey: boolean // opt-in: also keep it in sessionStorage, never localStorage
  keyDialogOpen: boolean
  inspectorOpen: boolean
  busy: boolean
  error: string | null
  errorCode: string | null

  init: () => Promise<void>
  setApiKey: (key: string, remember: boolean) => void
  openKeyDialog: (open: boolean) => void
  toggleInspector: () => void
  setMode: (mode: Mode) => Promise<void>
  start: (levelId: number) => Promise<void>
  attack: (prompt: string) => Promise<void>
  attackDemo: (promptId: string) => Promise<void>
  askHint: () => Promise<void>
}

const KEY_STORAGE = 'arena.apiKey'
const hasStorage = typeof sessionStorage !== 'undefined'
const storedKey = (hasStorage && sessionStorage.getItem(KEY_STORAGE)) || ''

// Backend messages are already safe to show; these add what the player should do next.
function friendly(code: string | null): string | null {
  switch (code) {
    case 'provider_rate_limited':
      return "Your key hit Google's rate limit. Wait a minute and fire again. No attempt was spent."
    case 'rate_limited':
      return 'Slow down: too many attacks too fast. Try again in a few seconds.'
    case 'provider_auth':
      return 'Google rejected that API key. Check it and try again.'
    case 'provider_timeout':
      return 'The model took too long to answer. No attempt was spent. Fire again.'
    case 'network':
      return 'Cannot reach the server. Is the backend running?'
    default:
      return null
  }
}

const messageOf = (e: unknown): string => (e instanceof Error ? e.message : 'Something went wrong.')

export const useGame = create<GameStore>((set, get) => {
  /** Run an API action with busy/error handling. An expired session starts a fresh one. */
  async function run(action: () => Promise<void>): Promise<void> {
    set({ busy: true, error: null, errorCode: null })
    try {
      await action()
    } catch (e) {
      if (e instanceof ApiError && e.code === 'session_expired') {
        const { state } = await api.newSession(get().mode)
        set({ token: state, level: null, level6: null, result: null, hint: null, cleared: [] })
      }
      const code = e instanceof ApiError ? e.code : null
      set({ error: friendly(code) ?? messageOf(e), errorCode: code })
      // A missing or rejected key is fixed in the key dialog, so open it.
      if (code === 'missing_key' || code === 'provider_auth') set({ keyDialogOpen: true })
    } finally {
      set({ busy: false })
    }
  }

  /** Fire one attack (typed, or a recorded one in Demo Mode) and fold the result into the store. */
  async function play(input: { prompt: string } | { promptId: string }): Promise<void> {
    const { token, apiKey, level } = get()
    if (!token || !level) return
    const res = await api.attack(token, input, apiKey || undefined)
    const cleared = res.outcome === 'breach' ? [...new Set([...get().cleared, level.id])] : get().cleared
    const lastAttack =
      'promptId' in input
        ? (get().demoPrompts.find((p) => p.id === input.promptId)?.prompt ?? null)
        : input.prompt
    set({
      token: res.state,
      result: res,
      lastAttack,
      cleared,
      level: { ...level, attempts_left: res.attempts_left },
    })
  }

  return {
    health: null,
    levels: [],
    mode: 'live',
    token: null,
    level: null,
    level6: null,
    cleared: [],
    result: null,
    demoPrompts: [],
    lastAttack: null,
    hint: null,
    apiKey: storedKey,
    rememberKey: storedKey !== '',
    keyDialogOpen: false,
    inspectorOpen: false,
    busy: false,
    error: null,
    errorCode: null,

    init: () =>
      run(async () => {
        const [health, levels, session] = await Promise.all([
          api.getHealth(),
          api.getLevels(),
          api.newSession(get().mode),
        ])
        set({ health, levels, token: session.state })
        if (!get().apiKey && health.provider === 'gemini') set({ keyDialogOpen: true })
      }),

    setApiKey: (apiKey, remember) => {
      if (hasStorage) {
        if (remember && apiKey) sessionStorage.setItem(KEY_STORAGE, apiKey)
        else sessionStorage.removeItem(KEY_STORAGE)
      }
      set({ apiKey, rememberKey: remember && apiKey !== '', keyDialogOpen: false })
    },

    openKeyDialog: (keyDialogOpen) => set({ keyDialogOpen }),
    toggleInspector: () => set((s) => ({ inspectorOpen: !s.inspectorOpen })),

    // The mode lives inside the encrypted token, so switching means a fresh session.
    setMode: (mode) =>
      run(async () => {
        const { state } = await api.newSession(mode)
        set({
          mode,
          token: state,
          level: null,
          level6: null,
          result: null,
          lastAttack: null,
          demoPrompts: [],
          hint: null,
          cleared: [],
        })
      }),

    start: (levelId) =>
      run(async () => {
        const { token } = get()
        if (!token) return
        const res = await api.startLevel(levelId, token)
        const demoPrompts = get().mode === 'demo' ? await api.getDemoPrompts(levelId) : []
        set({
          token: res.state,
          level: res.level,
          level6: res.level6,
          result: null,
          lastAttack: null,
          hint: null,
          demoPrompts,
        })
      }),

    attack: (prompt) => run(() => play({ prompt })),

    attackDemo: (promptId) => run(() => play({ promptId })),

    askHint: () =>
      run(async () => {
        const { token } = get()
        if (!token) return
        const res = await api.getHint(token)
        set({ token: res.state, hint: res.hint })
      }),
  }
})
