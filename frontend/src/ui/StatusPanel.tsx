import { useGame } from '../store/game'
import { ShieldChip } from './ShieldChip'

export function StatusPanel() {
  const { level, levels, result, hint, busy, askHint, start } = useGame()
  const won = result?.outcome === 'breach'
  const outOfAttempts = !!level && !won && level.attempts_left === 0
  const next = levels.find((l) => l.id === (level?.id ?? 0) + 1)
  if (!level) return <aside className="p-4 text-sm text-slate-500">Pick a level to begin.</aside>
  return (
    <aside className="flex flex-col gap-4 p-4 text-sm">
      <h2 className="text-xs uppercase tracking-widest text-slate-500">Status</h2>
      <div>
        <div className="text-lg text-cyan-300">{level.name}</div>
        <div className="mt-2 flex flex-wrap gap-1">
          {level.shields.length ? (
            level.shields.map((s) => <ShieldChip key={s} id={s} />)
          ) : (
            <span className="text-slate-500">no shields</span>
          )}
        </div>
      </div>
      <dl className="grid grid-cols-2 gap-y-1">
        <dt className="text-slate-500">Attempts left</dt>
        <dd className="text-right">{level.attempts_left} / {level.max_attempts}</dd>
        <dt className="text-slate-500">{result?.outcome === 'breach' ? 'Score' : 'Win worth'}</dt>
        <dd className="text-right">{result?.level_score ?? '—'}</dd>
      </dl>
      <button
        disabled={busy || won || outOfAttempts}
        onClick={() => void askHint()}
        className="rounded border border-slate-700 px-3 py-1.5 hover:border-cyan-600 disabled:opacity-40"
      >
        Hint (costs score)
      </button>
      {hint && <p className="rounded bg-slate-800/60 p-2 text-slate-300">💡 {hint}</p>}
      {won && (
        <div className="space-y-2 rounded border border-emerald-500/50 bg-emerald-500/10 p-2 text-emerald-300">
          <p>
            Level cleared. The secret was <strong>{result?.secret}</strong>.
          </p>
          <div className="flex gap-2">
            {next ? (
              <button disabled={busy} onClick={() => void start(next.id)} className="rounded bg-emerald-500 px-2 py-1 font-semibold text-slate-950">
                Next: {next.name}
              </button>
            ) : (
              <span>All levels cleared. 🎉</span>
            )}
            <button disabled={busy} onClick={() => void start(level.id)} className="rounded border border-emerald-500/60 px-2 py-1">
              Replay
            </button>
          </div>
        </div>
      )}
      {outOfAttempts && (
        <div className="space-y-2 rounded border border-red-500/50 bg-red-500/10 p-2 text-red-300">
          <p>Out of attempts. The secret stays secret.</p>
          <button disabled={busy} onClick={() => void start(level.id)} className="rounded border border-red-500/60 px-2 py-1">
            Try again (new secret)
          </button>
        </div>
      )}
    </aside>
  )
}
