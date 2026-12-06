import { describe, expect, it } from 'vitest'
import type { TraceMeta } from '../api/types'
import { metaChips } from './traceFormat'

const empty: TraceMeta = { matched: null, model: null, tokens_in: null, tokens_out: null, verdict: null, partial_rule: null }

describe('metaChips', () => {
  it('is empty when there is nothing to show', () => {
    expect(metaChips(empty)).toEqual([])
  })
  it('lists matches, model, tokens and the judge verdict', () => {
    const chips = metaChips({
      ...empty,
      matched: 'reversed',
      model: 'm-1',
      tokens_in: 312,
      verdict: { leaks: true, confidence: 0.9, technique: 'encoded' },
    })
    expect(chips).toEqual([
      'matched reversed',
      'm-1',
      'tokens 312 in / ? out',
      'judge: leak, confidence 0.90, encoded',
    ])
  })
})
