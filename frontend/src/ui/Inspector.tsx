import { useGame } from '../store/game'
import { LAYER_LABEL, STATUS_STYLE, metaChips } from './traceFormat'

export function Inspector() {
  const { inspectorOpen, toggleInspector, result } = useGame()
  if (!inspectorOpen) return null
  const trace = result?.trace ?? []

  return (
    <aside
      aria-label="Pipeline inspector"
      className="fixed inset-y-0 right-0 z-10 flex w-[26rem] max-w-full flex-col border-l border-line bg-panel shadow-2xl"
    >
      <header className="flex items-center justify-between border-b border-line px-4 py-3">
        <h2 className="text-lg font-semibold">How that attack was judged</h2>
        <button onClick={toggleInspector} className="rounded px-2 text-muted hover:text-text" aria-label="Close">
          ✕
        </button>
      </header>
      <ol className="flex-1 space-y-2 overflow-y-auto p-4 text-sm">
        {trace.length === 0 && <li className="text-muted">Fire an attack to see what each shield did with it.</li>}
        {trace.map((step, i) => (
          <li key={i} className={`rounded-md border-l-4 bg-raised p-3 ${STATUS_STYLE[step.status]}`}>
            <div className="flex items-baseline justify-between gap-3">
              <span className="font-semibold text-text">{LAYER_LABEL[step.layer]}</span>
              <span className="text-xs">{step.status}</span>
            </div>
            <p className="mt-1 break-words text-text">{step.detail}</p>
            <div className="mt-2 flex flex-wrap gap-1.5 font-mono text-[11px] text-muted">
              {step.latency_ms > 0 && <span>{step.latency_ms} ms</span>}
              {metaChips(step.meta).map((c) => (
                <span key={c} className="rounded bg-ink px-1.5 py-0.5">{c}</span>
              ))}
            </div>
          </li>
        ))}
      </ol>
    </aside>
  )
}
