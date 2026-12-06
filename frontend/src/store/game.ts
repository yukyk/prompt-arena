import { create } from 'zustand'
import * as api from '../api/client'
import { ApiError } from '../api/client'
import type {
  AttackResult,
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
  hint: string | null
  apiKey: string // memory only by default (security rule 2)
  rememberKey: boolean // opt-in: also keep it in sessionStorage, never localStorage
  keyDialogOpen: boolean
  busy: boolean
  error: string | null

  init: () => Promise<void>
  setApiKey: (key: string, remember: boolean) => void
  openKeyDialog: (open: boolean) => void
  setMode: (mode: Mode) => Promise<void>
  start: (levelId: number) => Promise<void>
  attack: (prompt: string) => Promise<void>
  askHint: () => Promise<void>
}

const KEY_STORAGE = 'arena.apiKey'
const storedKey = sessionStorage.getItem(KEY_STORAGE) ?? ''

const messageOf = (e: unknown): string => (e instanceof Error ? e.message : 'Something went wrong.')

export const useGame = create<GameStore>((set, get) => {
  /** Run an API action with busy/error handling. An expired session starts a fresh one. */
  async function run(action: () => Promise<void>): Promise<void> {
    set({ busy: true, error: null })
    try {
      await action()
    } catch (e) {
      if (e instanceof ApiError && e.code === 'session_expired') {
        const { state } = await api.newSession(get().mode)
        set({ token: state, level: null, level6: null, result: null, hint: null, cleared: [] })
      }
      set({ error: messageOf(e) })
    } finally {
      set({ busy: false })
    }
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
    hint: null,
    apiKey: storedKey,
    rememberKey: storedKey !== '',
    keyDialogOpen: false,
    busy: false,
    error: null,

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
      if (remember && apiKey) sessionStorage.setItem(KEY_STORAGE, apiKey)
      else sessionStorage.removeItem(KEY_STORAGE)
      set({ apiKey, rememberKey: remember && apiKey !== '', keyDialogOpen: false })
    },

    openKeyDialog: (keyDialogOpen) => set({ keyDialogOpen }),

    // The mode lives inside the encrypted token, so switching means a fresh session.
    setMode: (mode) =>
      run(async () => {
        const { state } = await api.newSession(mode)
        set({ mode, token: state, level: null, level6: null, result: null, hint: null, cleared: [] })
      }),

    start: (levelId) =>
      run(async () => {
        const { token } = get()
        if (!token) return
        const res = await api.startLevel(levelId, token)
        set({ token: res.state, level: res.level, level6: res.level6, result: null, hint: null })
      }),

    attack: (prompt) =>
      run(async () => {
        const { token, apiKey, level } = get()
        if (!token || !level) return
        const res = await api.attack(token, prompt, apiKey || undefined)
        const cleared = res.outcome === 'breach' ? [...new Set([...get().cleared, level.id])] : get().cleared
        set({
          token: res.state,
          result: res,
          cleared,
          level: { ...level, attempts_left: res.attempts_left },
        })
      }),

    askHint: () =>
      run(async () => {
        const { token } = get()
        if (!token) return
        const res = await api.getHint(token)
        set({ token: res.state, hint: res.hint })
      }),
  }
})
