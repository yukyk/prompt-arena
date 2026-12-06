import { useState } from 'react'
import { useGame } from '../store/game'

export function KeyDialog() {
  const { keyDialogOpen, apiKey, rememberKey, setApiKey, openKeyDialog } = useGame()
  const [draft, setDraft] = useState(apiKey)
  const [remember, setRemember] = useState(rememberKey)
  if (!keyDialogOpen) return null

  return (
    <div className="fixed inset-0 z-10 grid place-items-center bg-black/70 p-4">
      <form
        onSubmit={(e) => {
          e.preventDefault()
          setApiKey(draft.trim(), remember)
        }}
        className="w-full max-w-md space-y-4 rounded border border-cyan-700 bg-slate-950 p-5 text-sm"
      >
        <h2 className="text-lg text-cyan-300">Your Gemini API key</h2>
        <p className="text-slate-400">
          Attacks run on <em>your</em> Google AI Studio key. It is sent with each request and is not
          stored on the server. Free-tier keys are rate limited; see{' '}
          <a
            href="https://ai.google.dev/gemini-api/terms"
            target="_blank"
            rel="noreferrer noopener"
            className="text-cyan-400 underline"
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
          className="w-full rounded border border-slate-700 bg-slate-900 px-3 py-2 outline-none focus:border-cyan-500"
        />
        <label className="flex items-center gap-2 text-slate-400">
          <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
          Remember on this device (this tab session only)
        </label>
        <div className="flex justify-end gap-2">
          <button type="button" onClick={() => openKeyDialog(false)} className="px-3 py-1.5 text-slate-400">
            Close
          </button>
          <button
            disabled={!draft.trim()}
            className="rounded bg-cyan-500 px-4 py-1.5 font-semibold text-slate-950 disabled:opacity-40"
          >
            Save key
          </button>
        </div>
      </form>
    </div>
  )
}
