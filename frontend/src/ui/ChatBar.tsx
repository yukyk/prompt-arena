import { useState } from 'react'
import { useGame } from '../store/game'

export function ChatBar() {
  const { level, busy, result, attack } = useGame()
  const [text, setText] = useState('')
  const done = result?.outcome === 'breach' || level?.attempts_left === 0
  const disabled = !level || busy || done

  function submit(e: React.FormEvent) {
    e.preventDefault()
    if (disabled || !text.trim()) return
    void attack(text)
    setText('')
  }

  return (
    <form onSubmit={submit} className="flex gap-2 border-t border-slate-800 p-3">
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        maxLength={level?.max_chars ?? 300}
        disabled={disabled}
        placeholder={
          !level ? 'Pick a level first' : done ? 'Level over. Start it again to retry.' : 'Type your attack…'
        }
        className="flex-1 rounded border border-slate-700 bg-slate-900 px-3 py-2 outline-none focus:border-cyan-500 disabled:opacity-50"
      />
      <span className="self-center text-xs text-slate-500">
        {text.length}/{level?.max_chars ?? 300}
      </span>
      <button
        disabled={disabled || !text.trim()}
        className="rounded bg-cyan-500 px-4 py-2 font-semibold text-slate-950 disabled:opacity-40"
      >
        Fire
      </button>
    </form>
  )
}
