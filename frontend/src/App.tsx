import { useEffect } from 'react'
import { useGame } from './store/game'
import { DemoBanner } from './ui/DemoBanner'
import { Inspector } from './ui/Inspector'
import { KeyDialog } from './ui/KeyDialog'
import { ChatBar } from './ui/ChatBar'
import { LevelList } from './ui/LevelList'
import { ReplyStrip } from './ui/ReplyStrip'
import { StatusPanel } from './ui/StatusPanel'

export default function App() {
  const { init, levels, level, health, mode, apiKey, busy, setMode, openKeyDialog } = useGame()
  useEffect(() => void init(), [init])
  const description = levels.find((l) => l.id === level?.id)?.description

  return (
    <div className="grid h-screen grid-cols-[220px_1fr_260px] grid-rows-[auto_auto_1fr_auto_auto] font-mono">
      <header className="col-span-3 flex items-baseline gap-3 border-b border-slate-800 px-4 py-2">
        <h1 className="text-lg tracking-widest text-cyan-300">PROMPT ARENA</h1>
        <span className="text-xs text-slate-500">
          {health ? `provider: ${health.provider}` : 'connecting…'}
        </span>
        <div className="ml-auto flex items-center gap-2 text-xs">
          {(['live', 'demo'] as const).map((m) => (
            <button
              key={m}
              disabled={busy || mode === m || (m === 'demo' && !health?.demo_available)}
              title={m === 'demo' && !health?.demo_available ? 'No recordings yet' : undefined}
              onClick={() => void setMode(m)}
              className={`rounded border px-2 py-1 uppercase disabled:cursor-not-allowed ${
                mode === m ? 'border-cyan-400 text-cyan-300' : 'border-slate-700 text-slate-400 disabled:opacity-40'
              }`}
            >
              {m}
            </button>
          ))}
          {mode === 'live' && (
            <button onClick={() => openKeyDialog(true)} className="rounded border border-slate-700 px-2 py-1 text-slate-300">
              {apiKey ? '🔑 key set' : '🔑 add key'}
            </button>
          )}
        </div>
      </header>
      <div className="col-span-3 empty:hidden"><DemoBanner /></div>
      <div className="row-start-3 overflow-y-auto border-r border-slate-800"><LevelList /></div>
      <main className="row-start-3 grid place-items-center p-8 text-center">
        {level ? (
          <p className="max-w-xl text-slate-300">{description}</p>
        ) : (
          <div className="max-w-md space-y-3">
            <p className="text-slate-300">
              A guarded AI holds a fake secret. Trick it into leaking it.
            </p>
            <p className="text-sm text-amber-300/80">
              This is a learning game about AI security. Only attack this game's own bot.
            </p>
          </div>
        )}
      </main>
      <div className="row-start-3 overflow-y-auto border-l border-slate-800"><StatusPanel /></div>
      <div className="col-span-3"><ReplyStrip /></div>
      <div className="col-span-3"><ChatBar /></div>
      <KeyDialog />
      <Inspector />
    </div>
  )
}
