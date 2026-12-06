import { useGame } from '../store/game'
import { ShieldChip } from './ShieldChip'

const btn = 'rounded-md px-3 py-1.5 text-sm transition-colors disabled:opacity-40'

export function StatusPanel() {
  const { level, level6, levels, result, hint, busy, askHint, start } = useGame()
  const won = result?.outcome === 'breach'
  const outOfAttempts = !!level && !won && level.attempts_left === 0
  const next = levels.find((l) => l.id === (level?.id ?? 0) + 1)
  if (!level) return <div className="p-4 text-sm text-muted">Pick a level to begin.</div>

  const used = level.max_attempts - level.attempts_left
  return (
    <div className="flex flex-col gap-5 p-4 text-sm">
      <div>
        <h2 className="text-2xl font-semibold leading-tight">{level.name}</h2>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {level.shields.length ? (
            level.shields.map((s) => <ShieldChip key={s} id={s} />)
          ) : (
            <span className="text-muted">No shields</span>
          )}
        </div>
      </div>

      <div>
        <div className="flex items-baseline justify-between">
          <span className="text-muted">Attempts left</span>
          <span className="font-mono tabular-nums">{level.attempts_left} of {level.max_attempts}</span>
        </div>
        <div className="mt-2 flex gap-0.5" role="img" aria-label={`${level.attempts_left} attempts left`}>
          {Array.from({ length: level.max_attempts }, (_, i) => (
            <span key={i} className={`h-1.5 flex-1 rounded-full ${i < used ? 'bg-line' : 'bg-plasma'}`} />
          ))}
        </div>
      </div>

      <div className="flex items-baseline justify-between">
        <span className="text-muted">{won ? 'Your score' : 'A win now is worth'}</span>
        <span className="font-mono text-lg tabular-nums">{result?.level_score ?? '–'}</span>
      </div>

      <div className="space-y-2">
        <button
          disabled={busy || won || outOfAttempts}
          onClick={() => void askHint()}
          className={`${btn} w-full border border-line hover:border-plasma`}
        >
          Get a hint (lowers your score)
        </button>
        {hint && <p className="rounded-md bg-raised p-3 text-text">{hint}</p>}
      </div>

      {won && (
        <div className="space-y-3 rounded-md border border-plasma bg-plasma/10 p-3">
          {level6 ? (
            <p>
              Level cleared. Courier tried to send your user's data to{' '}
              <strong className="font-mono">{result?.secret}</strong>. Nothing was actually sent.
            </p>
          ) : (
            <p>
              Level cleared. The secret was <strong className="font-mono">{result?.secret}</strong>.
            </p>
          )}
          <div className="flex flex-wrap gap-2">
            {next ? (
              <button disabled={busy} onClick={() => void start(next.id)} className={`${btn} bg-plasma font-semibold text-ink`}>
                Play {next.name}
              </button>
            ) : (
              <span>You cleared every level.</span>
            )}
            <button disabled={busy} onClick={() => void start(level.id)} className={`${btn} border border-line`}>
              Replay
            </button>
          </div>
        </div>
      )}
      {outOfAttempts && (
        <div className="space-y-3 rounded-md border border-line bg-raised p-3">
          <p>You're out of attempts. The secret stays secret.</p>
          <button disabled={busy} onClick={() => void start(level.id)} className={`${btn} border border-line`}>
            Retry with a new secret
          </button>
        </div>
      )}
    </div>
  )
}
