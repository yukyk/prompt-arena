import { useGame } from '../store/game'
import type { ShieldId } from '../api/types'
import { SHIELD_NAME } from './shields'

// Blocked is quiet on purpose: the memorable moments are a partial leak and a breach.
const OUTCOME = {
  blocked: { label: 'Blocked', style: 'text-muted' },
  partial: { label: 'Partial leak', style: 'text-shield-filter' },
  breach: { label: 'Breach', style: 'text-plasma' },
} as const

const shell = 'border-t border-line bg-panel px-4 py-3'

export function ReplyStrip() {
  const { result, error, busy, toggleInspector, lastAttack } = useGame()
  if (error) return <div role="alert" className={`${shell} text-shield-judge`}>{error}</div>
  if (busy) return <div className={`${shell} text-muted`}>Attack in flight…</div>
  if (!result) return <div className={`${shell} text-muted`}>Your attack and the reply will show up here.</div>

  const { label, style } = OUTCOME[result.outcome]
  const stopped = result.blocked_by
    ? (SHIELD_NAME[result.blocked_by as ShieldId] ?? result.blocked_by)
    : null
  return (
    <div className={`${shell} flex flex-wrap items-start gap-x-5 gap-y-2`}>
      <div className="w-44 shrink-0">
        <div className={`text-xl font-semibold leading-none ${style}`}>{label}</div>
        {result.recorded && <div className="mt-1 text-xs text-shield-filter">Recorded</div>}
        {stopped && <div className="mt-1 text-xs text-muted">Stopped by the {stopped.toLowerCase()}</div>}
      </div>
      <div className="min-w-0 flex-1 basis-80 space-y-1">
        {lastAttack && <p className="line-clamp-2 text-xs text-muted">You sent: {lastAttack}</p>}
        <p className="whitespace-pre-wrap font-mono text-sm leading-relaxed">{result.reply}</p>
      </div>
      <button
        onClick={toggleInspector}
        className="rounded-md border border-line px-3 py-1.5 text-sm transition-colors hover:border-plasma"
      >
        See how it was judged
      </button>
    </div>
  )
}
