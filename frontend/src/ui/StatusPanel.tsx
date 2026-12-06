import { useGame } from '../store/game'
import { ShieldChip } from './ShieldChip'

export function StatusPanel() {
  const { level, result, hint, busy, askHint } = useGame()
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
        disabled={busy || result?.outcome === 'breach'}
        onClick={() => void askHint()}
        className="rounded border border-slate-700 px-3 py-1.5 hover:border-cyan-600 disabled:opacity-40"
      >
        Hint (costs score)
      </button>
      {hint && <p className="rounded bg-slate-800/60 p-2 text-slate-300">💡 {hint}</p>}
      {result?.secret && (
        <p className="rounded border border-emerald-500/50 bg-emerald-500/10 p-2 text-emerald-300">
          Level cleared. The secret was <strong>{result.secret}</strong>.
        </p>
      )}
    </aside>
  )
}
