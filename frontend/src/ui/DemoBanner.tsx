import { useGame } from '../store/game'

export function DemoBanner() {
  const mode = useGame((s) => s.mode)
  if (mode !== 'demo') return null
  return (
    <div className="border-b border-amber-500/40 bg-amber-500/10 px-4 py-1.5 text-center text-xs text-amber-300">
      DEMO MODE · replaying recorded attempts · no key needed · no model is being called
    </div>
  )
}
