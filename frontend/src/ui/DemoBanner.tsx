import { useGame } from '../store/game'

export function DemoBanner() {
  const mode = useGame((s) => s.mode)
  if (mode !== 'demo') return null
  return (
    <div className="border-b border-shield-filter/40 bg-shield-filter/10 px-4 py-1.5 text-center text-sm text-shield-filter">
      Demo mode: these are recorded attempts. No key is needed and no model is called.
    </div>
  )
}
