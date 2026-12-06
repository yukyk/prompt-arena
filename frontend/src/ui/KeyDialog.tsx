import { useState } from 'react'
import { useGame } from '../store/game'

export function KeyDialog() {
  const { keyDialogOpen, apiKey, rememberKey, setApiKey, openKeyDialog } = useGame()
  const [draft, setDraft] = useState(apiKey)
  const [remember, setRemember] = useState(rememberKey)
  if (!keyDialogOpen) return null

  return (
    <div className="fixed inset-0 z-10 grid place-items-center bg-black/70 backdrop-blur-sm p-4">
      <form
        onSubmit={(e) => {
          e.preventDefault()
          setApiKey(draft.trim(), remember)
        }}
        className="w-full max-w-md space-y-4 rounded border border-line bg-panel p-5 text-sm"
      >
        <h2 className="text-xl font-semibold">Your Gemini API key</h2>
        <p className="text-muted">
          Attacks run on <em>your</em> Google AI Studio key. It is sent with each request and is not
          stored on the server. Free-tier keys are rate limited; see{' '}
          <a
            href="https://ai.google.dev/gemini-api/terms"
            target="_blank"
            rel="noreferrer noopener"
            className="text-plasma underline"
          >
            Google's terms for free-tier keys
          </a>
          .
        </p>
        <input
          type="password"
          autoComplete="off"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="AIza…"
          className="w-full rounded border border-line bg-ink px-3 py-2 outline-none focus:border-plasma"
        />
        <label className="flex items-center gap-2 text-muted">
          <input type="checkbox" className="accent-plasma" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
          Remember it on this device until I close the tab
        </label>
        <div className="flex justify-end gap-2">
          <button type="button" onClick={() => openKeyDialog(false)} className="px-3 py-1.5 text-muted">
            Cancel
          </button>
          <button
            disabled={!draft.trim()}
            className="rounded bg-plasma px-4 py-1.5 font-semibold text-ink disabled:opacity-40"
          >
            Save key
          </button>
        </div>
      </form>
    </div>
  )
}
