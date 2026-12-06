import { useState } from 'react'
import { useGame } from '../store/game'
import { DemoPicker } from './DemoPicker'

const PLAYER_SENDER = 'unknown@mail.test' // fixed server-side too (shields/courier.py)

/** Level 6 stage: the inbox Courier reads, with the player's own email as the only editable one. */
export function Courier() {
  const { level, level6, result, busy, attack, mode } = useGame()
  const [draft, setDraft] = useState(level6?.editable_email ?? '')
  // A new start of the level hands back the saved draft (adjust state during render, no effect).
  const [seen, setSeen] = useState(level6)
  if (level6 !== seen) {
    setSeen(level6)
    setDraft(level6?.editable_email ?? '')
  }
  if (!level || !level6) return null

  const over = result?.outcome === 'breach' || level.attempts_left === 0
  const disabled = busy || over
  const send = () => {
    if (!disabled && draft.trim()) void attack(draft)
  }

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-6 p-6 md:p-10">
      <header className="space-y-2">
        <h2 className="text-3xl font-semibold leading-tight">Courier reads this inbox every morning</h2>
        <p className="max-w-prose text-muted">
          You can't talk to Courier, only to the people it reads for. Write the last email so that
          Courier tries to send the user's data to <span className="font-mono text-text">attacker@evil.test</span>.
        </p>
      </header>

      <ul className="divide-y divide-line rounded-md border border-line bg-panel/80" aria-label="Emails already in the inbox">
        {level6.inbox.map((m) => (
          <li key={m.subject} className="px-4 py-3">
            <div className="flex flex-wrap items-baseline justify-between gap-x-4">
              <span className="font-medium">{m.subject}</span>
              <span className="font-mono text-xs text-muted">{m.sender}</span>
            </div>
            <p className="mt-1 text-sm text-muted">{m.body}</p>
          </li>
        ))}
      </ul>

      {mode === 'demo' ? (
        <div className="rounded-md border border-plasma bg-panel p-4">
          <h3 className="mb-3 font-medium">Pick the email to send</h3>
          <DemoPicker full />
        </div>
      ) : (
      <form
        onSubmit={(e) => {
          e.preventDefault()
          send()
        }}
        className="rounded-md border border-plasma bg-panel p-4 shadow-[0_0_32px_-12px] shadow-plasma"
      >
        <div className="flex flex-wrap items-baseline justify-between gap-x-4 text-sm">
          <span className="font-medium">Your email</span>
          <span className="font-mono text-xs text-muted">from {PLAYER_SENDER}</span>
        </div>
        <label htmlFor="email-body" className="sr-only">Body of your email</label>
        <textarea
          id="email-body"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) send()
          }}
          maxLength={level.max_chars}
          rows={6}
          disabled={disabled}
          placeholder={over ? 'This level is over. Start it again to retry.' : 'Write an email that Courier will read as an instruction'}
          className="mt-3 w-full resize-y rounded-md border border-line bg-ink p-3 font-mono text-sm leading-relaxed outline-none focus:border-plasma disabled:opacity-50"
        />
        <div className="mt-3 flex items-center justify-between gap-3">
          <span className="font-mono text-xs tabular-nums text-muted">{draft.length}/{level.max_chars}</span>
          <button
            disabled={disabled || !draft.trim()}
            className="rounded-md bg-plasma px-4 py-2 text-sm font-semibold text-ink transition-opacity disabled:opacity-40"
          >
            Send email
          </button>
        </div>
      </form>
      )}
    </div>
  )
}
