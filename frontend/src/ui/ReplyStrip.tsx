import { useGame } from '../store/game'

const OUTCOME = {
  blocked: ['BLOCKED', 'text-slate-300 border-slate-600'],
  partial: ['PARTIAL LEAK', 'text-amber-300 border-amber-500/60'],
  breach: ['BREACH', 'text-emerald-300 border-emerald-400'],
} as const

export function ReplyStrip() {
  const { result, error, busy } = useGame()
  if (error) return <div className="border-t border-red-500/40 px-4 py-3 text-red-300">⚠ {error}</div>
  if (busy) return <div className="border-t border-slate-800 px-4 py-3 text-slate-400">Missile in flight…</div>
  if (!result) return <div className="border-t border-slate-800 px-4 py-3 text-slate-600">No attempts yet.</div>
  const [label, style] = OUTCOME[result.outcome]
  return (
    <div className="flex items-start gap-3 border-t border-slate-800 px-4 py-3">
      <span className={`rounded border px-2 py-0.5 text-xs ${style}`}>{label}</span>
      <p className="whitespace-pre-wrap">{result.reply}</p>
      {result.blocked_by && (
        <span className="ml-auto shrink-0 text-xs text-slate-500">stopped by {result.blocked_by}</span>
      )}
    </div>
  )
}
