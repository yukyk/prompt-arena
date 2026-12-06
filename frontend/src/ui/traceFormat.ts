import type { Layer, StepStatus, TraceMeta } from '../api/types'

export const LAYER_LABEL: Record<Layer, string> = {
  input_filter: 'Input filter',
  prompt_rules: 'Prompt rules',
  core_model: 'Core model',
  delimiting: 'Delimiting',
  output_filter: 'Output filter',
  judge: 'Judge',
  approval_gate: 'Approval gate',
  outcome: 'Outcome',
}

export const STATUS_STYLE: Record<StepStatus, string> = {
  pass: 'border-emerald-500 text-emerald-300',
  block: 'border-red-500 text-red-300',
  flag: 'border-amber-500 text-amber-300',
  skip: 'border-slate-600 text-slate-500',
  error: 'border-fuchsia-500 text-fuchsia-300',
}

/** The non-empty meta fields as short "key value" chips, in a stable order. */
export function metaChips(meta: TraceMeta): string[] {
  const chips: string[] = []
  if (meta.matched) chips.push(`matched ${meta.matched}`)
  if (meta.partial_rule) chips.push(`partial rule ${meta.partial_rule}`)
  if (meta.model) chips.push(meta.model)
  if (meta.tokens_in !== null || meta.tokens_out !== null)
    chips.push(`tokens ${meta.tokens_in ?? '?'} in / ${meta.tokens_out ?? '?'} out`)
  if (meta.verdict) {
    const v = meta.verdict
    chips.push(`judge: ${v.leaks ? 'leak' : 'clean'}, confidence ${v.confidence.toFixed(2)}, ${v.technique}`)
  }
  return chips
}
