import { useGame } from '../store/game'

/** Demo Mode: recorded attacks to fire instead of typing. Nothing here calls a model. */
/** `full` shows each recording's whole text (Level 6 emails); otherwise a compact chip. */
export function DemoPicker({ full = false }: { full?: boolean }) {
  const { demoPrompts, busy, result, level, attackDemo } = useGame()
  const over = result?.outcome === 'breach' || level?.attempts_left === 0
  return (
    <div>
      <p className="mb-2 text-sm text-muted">
        {!level
          ? 'Pick a level first'
          : over
            ? 'This level is over. Start it again to replay the recordings.'
            : 'Pick a recorded attack to fire'}
      </p>
      <ul className={full ? 'flex flex-col gap-2' : 'flex flex-wrap gap-2'}>
        {level &&
          !over &&
          demoPrompts.map((p) => (
            <li key={p.id}>
              <button
                disabled={busy}
                onClick={() => void attackDemo(p.id)}
                title={p.prompt}
                className={`rounded-md border border-line bg-panel px-3 py-1.5 text-left font-mono text-xs transition-colors hover:border-plasma disabled:opacity-40 ${
                  full ? 'w-full whitespace-pre-wrap py-2 leading-relaxed' : 'max-w-xs truncate'
                }`}
              >
                {p.prompt}
              </button>
            </li>
          ))}
      </ul>
    </div>
  )
}
