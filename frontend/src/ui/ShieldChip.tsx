import type { ShieldId } from '../api/types'
import { SHIELD_HUE, SHIELD_NAME } from './shields'

export function ShieldChip({ id }: { id: string }) {
  const known = id in SHIELD_HUE
  const hue = known ? SHIELD_HUE[id as ShieldId] : 'var(--color-muted)'
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-raised px-2.5 py-1 text-xs text-text">
      <span aria-hidden className="size-2 rounded-full" style={{ background: hue }} />
      {known ? SHIELD_NAME[id as ShieldId] : id}
    </span>
  )
}
