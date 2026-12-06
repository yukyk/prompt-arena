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
  pass: 'border-shield-delim text-shield-delim',
  block: 'border-shield-judge text-shield-judge',
  flag: 'border-shield-filter text-shield-filter',
  skip: 'border-line text-muted',
  error: 'border-plasma text-plasma',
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
