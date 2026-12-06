import type { ShieldId } from '../api/types'

// Colour by type, shared with the 3D scene later: blue prompt rules, amber filters, red judge, green delimiting.
const STYLE: Record<ShieldId, string> = {
  prompt_rules: 'border-sky-500/60 text-sky-300',
  input_filter: 'border-amber-500/60 text-amber-300',
  output_filter: 'border-amber-500/60 text-amber-300',
  judge: 'border-red-500/60 text-red-300',
  delimiting: 'border-emerald-500/60 text-emerald-300',
}

export function ShieldChip({ id }: { id: string }) {
  const style = STYLE[id as ShieldId] ?? 'border-slate-600 text-slate-300'
  return (
    <span className={`rounded border px-1.5 py-0.5 text-[11px] uppercase tracking-wide ${style}`}>
      {id.replace('_', ' ')}
    </span>
  )
}
