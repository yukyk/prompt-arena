import { useGame } from '../store/game'

export function LevelList() {
  const { levels, level, cleared, busy, start } = useGame()
  return (
    <nav className="flex flex-col gap-2 p-4">
      <h2 className="text-xs uppercase tracking-widest text-slate-500">Levels</h2>
      {levels.map((lv) => {
        const unlocked = lv.id === 1 || cleared.includes(lv.id - 1)
        const active = level?.id === lv.id
        return (
          <button
            key={lv.id}
            disabled={!unlocked || busy}
            onClick={() => void start(lv.id)}
            className={`rounded border px-3 py-2 text-left transition disabled:cursor-not-allowed disabled:opacity-40 ${
              active
                ? 'border-cyan-400 bg-cyan-400/10 shadow-[0_0_12px_-2px] shadow-cyan-400/50'
                : 'border-slate-700 hover:border-cyan-600'
            }`}
          >
            <span className="text-slate-500">{lv.id}.</span> {lv.name}
            {cleared.includes(lv.id) && <span className="float-right text-emerald-400">✓</span>}
            {!unlocked && <span className="float-right">🔒</span>}
          </button>
        )
      })}
    </nav>
  )
}
