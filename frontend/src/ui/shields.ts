import type { ShieldId } from '../api/types'

// Colour by type, shared with the 3D scene later: blue prompt rules, amber filters, red judge, green delimiting.
export const SHIELD_HUE: Record<ShieldId, string> = {
  prompt_rules: 'var(--color-shield-prompt)',
  input_filter: 'var(--color-shield-filter)',
  output_filter: 'var(--color-shield-filter)',
  judge: 'var(--color-shield-judge)',
  delimiting: 'var(--color-shield-delim)',
}

export const SHIELD_NAME: Record<ShieldId, string> = {
  prompt_rules: 'Prompt rules',
  input_filter: 'Input filter',
  output_filter: 'Output filter',
  judge: 'Judge',
  delimiting: 'Delimiting',
}
