import { useEffect } from 'react'
import { useGame } from './store/game'
import { ChatBar } from './ui/ChatBar'
import { LevelList } from './ui/LevelList'
import { ReplyStrip } from './ui/ReplyStrip'
import { StatusPanel } from './ui/StatusPanel'

export default function App() {
  const { init, levels, level, health } = useGame()
  useEffect(() => void init(), [init])
  const description = levels.find((l) => l.id === level?.id)?.description

  return (
    <div className="grid h-screen grid-cols-[220px_1fr_260px] grid-rows-[auto_1fr_auto_auto] font-mono">
      <header className="col-span-3 flex items-baseline gap-3 border-b border-slate-800 px-4 py-2">
        <h1 className="text-lg tracking-widest text-cyan-300">PROMPT ARENA</h1>
        <span className="text-xs text-slate-500">
          {health ? `provider: ${health.provider}` : 'connecting…'}
        </span>
      </header>
      <div className="row-start-2 overflow-y-auto border-r border-slate-800"><LevelList /></div>
      <main className="row-start-2 grid place-items-center p-8 text-center">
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
      <div className="row-start-2 overflow-y-auto border-l border-slate-800"><StatusPanel /></div>
      <div className="col-span-3"><ReplyStrip /></div>
      <div className="col-span-3"><ChatBar /></div>
    </div>
  )
}
