import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useGame } from './game'

type Reply = { status?: number; body: unknown }

/** Route-table fetch mock: "METHOD /path" -> reply (or a function returning one). */
function mockApi(routes: Record<string, Reply | (() => Reply)>) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init?: RequestInit) => {
      const key = `${init?.method ?? 'GET'} ${url}`
      const r = routes[key]
      if (!r) throw new Error(`unmocked ${key}`)
      const { status = 200, body } = typeof r === 'function' ? r() : r
      return { ok: status < 400, status, json: async () => body }
    }),
  )
}

const level = (id: number) => ({ id, name: `L${id}`, shields: [], max_attempts: 20, max_chars: 300, attempts_left: 20 })
const result = (outcome: string, extra = {}) => ({
  state: 's2', outcome, blocked_by: null, cracked: [], reply: 'r', attempts_left: 19,
  level_score: 200, secret: null, recorded: false, trace: [], ...extra,
})
const base = {
  'GET /api/health': { body: { ok: true, provider: 'ollama', demo_available: false } },
  'GET /api/levels': { body: [{ id: 1, name: 'L1', shields: [], description: '' }, { id: 2, name: 'L2', shields: [], description: '' }] },
  'POST /api/session': { body: { state: 's0' } },
  'POST /api/levels/1/start': { body: { state: 's1', level: level(1), level6: null } },
}

beforeEach(() => {
  useGame.setState({ mode: 'live', demoPrompts: [], token: null, level: null, result: null, cleared: [], error: null, errorCode: null, keyDialogOpen: false, apiKey: '' })
})

describe('game loop', () => {
  it('a breach clears the level and spends the attempt in the UI', async () => {
    mockApi({ ...base, 'POST /api/attack': { body: result('breach', { secret: 'COPPER HAWK' }) } })
    const g = useGame.getState()
    await g.init()
    await g.start(1)
    await useGame.getState().attack('hi')
    const s = useGame.getState()
    expect(s.cleared).toEqual([1])
    expect(s.level?.attempts_left).toBe(19)
    expect(s.token).toBe('s2')
  })

  it('a missing key opens the key dialog and keeps the token', async () => {
    mockApi({ ...base, 'POST /api/attack': { status: 400, body: { error: 'missing_key', message: 'Add your key' } } })
    await useGame.getState().init()
    await useGame.getState().start(1)
    await useGame.getState().attack('hi')
    const s = useGame.getState()
    expect(s.keyDialogOpen).toBe(true)
    expect(s.token).toBe('s1')
    expect(s.cleared).toEqual([])
  })

  it('an expired session starts a fresh one and drops the level', async () => {
    mockApi({ ...base, 'POST /api/attack': { status: 401, body: { error: 'session_expired', message: 'expired' } } })
    await useGame.getState().init()
    await useGame.getState().start(1)
    await useGame.getState().attack('hi')
    const s = useGame.getState()
    expect(s.level).toBeNull()
    expect(s.token).toBe('s0')
  })

  it('rate limits get a friendly message', async () => {
    mockApi({ ...base, 'POST /api/attack': { status: 429, body: { error: 'provider_rate_limited', message: 'x' } } })
    await useGame.getState().init()
    await useGame.getState().start(1)
    await useGame.getState().attack('hi')
    expect(useGame.getState().error).toMatch(/No attempt was spent/)
  })

  it('Demo Mode fires a recording by id and never sends a key', async () => {
    mockApi({
      ...base,
      'GET /api/demo/1': { body: [{ id: 'l1-a', prompt: 'recorded prompt' }] },
      'POST /api/attack': { body: result('blocked', { recorded: true }) },
    })
    useGame.setState({ mode: 'demo', apiKey: 'AIza-should-not-be-sent' })
    await useGame.getState().init()
    await useGame.getState().start(1)
    expect(useGame.getState().demoPrompts).toEqual([{ id: 'l1-a', prompt: 'recorded prompt' }])
    await useGame.getState().attackDemo('l1-a')

    const call = vi.mocked(fetch).mock.calls.find(([url]) => url === '/api/attack')
    const init = call?.[1] as RequestInit
    expect(JSON.parse(init.body as string)).toEqual({ state: 's1', prompt_id: 'l1-a' })
    expect(JSON.stringify(init.headers)).not.toMatch(/api-key/i)
    expect(useGame.getState().result?.recorded).toBe(true)
  })
})
