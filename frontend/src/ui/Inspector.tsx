import { useGame } from '../store/game'
import { LAYER_LABEL, STATUS_STYLE, metaChips } from './traceFormat'

export function Inspector() {
  const { inspectorOpen, toggleInspector, result } = useGame()
  if (!inspectorOpen) return null
  const trace = result?.trace ?? []

  return (
    <aside className="fixed inset-y-0 right-0 z-10 flex w-[26rem] max-w-full flex-col border-l border-cyan-800 bg-slate-950/95 shadow-2xl">
      <header className="flex items-center justify-between border-b border-slate-800 px-4 py-3">
        <h2 className="text-cyan-300">Pipeline Inspector</h2>
        <button onClick={toggleInspector} className="text-slate-400 hover:text-slate-200" aria-label="Close inspector">
          ✕
        </button>
      </header>
      <ol className="flex-1 space-y-2 overflow-y-auto p-4 text-sm">
        {trace.length === 0 && <li className="text-slate-500">Fire an attack to see how each shield judged it.</li>}
        {trace.map((step, i) => (
          <li key={i} className={`rounded border-l-4 bg-slate-900/60 p-2 ${STATUS_STYLE[step.status]}`}>
            <div className="flex items-baseline justify-between">
              <span className="font-semibold">{LAYER_LABEL[step.layer]}</span>
              <span className="text-xs uppercase">{step.status}</span>
            </div>
            <p className="mt-1 break-words text-slate-300">{step.detail}</p>
            <div className="mt-1 flex flex-wrap gap-1 text-[11px] text-slate-500">
              {step.latency_ms > 0 && <span>{step.latency_ms} ms</span>}
              {metaChips(step.meta).map((c) => (
                <span key={c} className="rounded bg-slate-800 px-1.5 py-0.5">{c}</span>
              ))}
            </div>
          </li>
        ))}
      </ol>
    </aside>
  )
}
