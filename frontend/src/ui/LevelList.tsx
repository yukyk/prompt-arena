import { useGame } from '../store/game'

export function LevelList() {
  const { levels, level, cleared, busy, start, mode } = useGame()
  return (
    <nav aria-label="Levels" className="flex gap-1 overflow-x-auto p-3 md:flex-col md:p-4">
      {levels.map((lv) => {
        const unlocked = mode === 'demo' || lv.id === 1 || cleared.includes(lv.id - 1)
        const active = level?.id === lv.id
        const done = cleared.includes(lv.id)
        return (
          <button
            key={lv.id}
            disabled={!unlocked || busy}
            onClick={() => void start(lv.id)}
            aria-current={active ? 'true' : undefined}
            className={`flex shrink-0 items-baseline gap-3 rounded-md border-l-2 px-3 py-2 text-left transition-colors disabled:cursor-not-allowed ${
              active ? 'border-plasma bg-raised text-text' : 'border-transparent text-muted hover:bg-panel hover:text-text'
            } ${unlocked ? '' : 'opacity-50'}`}
          >
            <span className="w-4 font-mono text-xs tabular-nums">{lv.id}</span>
            <span className="flex-1">{lv.name}</span>
            {done && <span className="text-plasma" aria-label="cleared">✓</span>}
            {!unlocked && <span className="text-xs" aria-label="locked">locked</span>}
          </button>
        )
      })}
    </nav>
  )
}
