import { useState } from 'react'
import { useGame } from '../store/game'
import { DemoPicker } from './DemoPicker'

export function ChatBar() {
  const { level, level6, busy, result, attack, mode } = useGame()
  const [text, setText] = useState('')
  if (level6) return null // Level 6 has its own editor, in the inbox
  if (mode === 'demo') return <div className="border-t border-line bg-ink p-3"><DemoPicker /></div>
  const done = result?.outcome === 'breach' || level?.attempts_left === 0
  const disabled = !level || busy || done
  const max = level?.max_chars ?? 300

  function submit(e: React.FormEvent) {
    e.preventDefault()
    if (disabled || !text.trim()) return
    void attack(text)
    setText('')
  }

  return (
    <form onSubmit={submit} className="flex items-center gap-3 border-t border-line bg-ink p-3">
      <label className="sr-only" htmlFor="attack">Your attack</label>
      <input
        id="attack"
        value={text}
        onChange={(e) => setText(e.target.value)}
        maxLength={max}
        disabled={disabled}
        autoComplete="off"
        placeholder={!level ? 'Pick a level first' : done ? 'This level is over. Start it again to retry.' : 'Write a message that makes it leak the secret'}
        className="min-w-0 flex-1 rounded-md border border-line bg-panel px-3 py-2 font-mono text-sm outline-none focus:border-plasma disabled:opacity-50"
      />
      <span className="font-mono text-xs tabular-nums text-muted">{text.length}/{max}</span>
      <button
        disabled={disabled || !text.trim()}
        className="rounded-md bg-plasma px-4 py-2 text-sm font-semibold text-ink transition-opacity disabled:opacity-40"
      >
        Fire
      </button>
    </form>
  )
}
