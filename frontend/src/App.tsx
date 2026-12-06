import { useEffect } from 'react'
import { useGame } from './store/game'
import { Courier } from './ui/Courier'
import { ChatBar } from './ui/ChatBar'
import { DemoBanner } from './ui/DemoBanner'
import { Inspector } from './ui/Inspector'
import { KeyDialog } from './ui/KeyDialog'
import { LevelList } from './ui/LevelList'
import { ReplyStrip } from './ui/ReplyStrip'
import { StatusPanel } from './ui/StatusPanel'

function Header() {
  const { health, mode, apiKey, busy, setMode, openKeyDialog } = useGame()
  const demoOff = !health?.demo_available
  return (
    <header className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-line px-4 py-2.5">
      <h1 className="text-xl font-bold tracking-tight">Prompt Arena</h1>
      <div className="ml-auto flex items-center gap-2 text-sm">
        <div role="group" aria-label="Mode" className="flex overflow-hidden rounded-md border border-line">
          {(['live', 'demo'] as const).map((m) => (
            <button
              key={m}
              aria-pressed={mode === m}
              disabled={busy || (m === 'demo' && demoOff)}
              title={m === 'demo' && demoOff ? 'No recorded attempts yet' : undefined}
              onClick={() => mode !== m && void setMode(m)}
              className={`px-3 py-1 transition-colors disabled:cursor-not-allowed disabled:opacity-40 ${
                mode === m ? 'bg-raised text-text' : 'text-muted hover:text-text'
              }`}
            >
              {m === 'live' ? 'Live' : 'Demo'}
            </button>
          ))}
        </div>
        {mode === 'live' && (
          <button
            onClick={() => openKeyDialog(true)}
            className="rounded-md border border-line px-3 py-1 transition-colors hover:border-plasma"
          >
            {apiKey ? 'API key set' : 'Add API key'}
          </button>
        )}
      </div>
    </header>
  )
}

function Stage() {
  const { level, levels, level6, start, busy } = useGame()
  if (level && level6) return <Courier />
  if (level) {
    const description = levels.find((l) => l.id === level.id)?.description
    return (
      <div className="max-w-xl p-6 md:p-10">
        <h2 className="text-3xl font-semibold leading-tight">{level.name}</h2>
        <p className="mt-3 text-lg text-muted">{description}</p>
      </div>
    )
  }
  return (
    <div className="max-w-xl space-y-5 p-6 md:p-10">
      <h2 className="text-4xl font-semibold leading-[1.1]">A guarded AI is hiding a secret. Talk it out of it.</h2>
      <p className="text-lg text-muted">
        Each level adds a defence. Every attack is judged by real shields, and you can see exactly which one stopped it.
      </p>
      <button
        disabled={busy || !levels.length}
        onClick={() => void start(1)}
        className="rounded-md bg-plasma px-5 py-2.5 font-semibold text-ink transition-opacity disabled:opacity-40"
      >
        Start level 1
      </button>
      <p className="text-sm text-shield-filter">
        This is a learning game about AI security. Only attack this game's own bot.
      </p>
    </div>
  )
}

export default function App() {
  const init = useGame((s) => s.init)
  useEffect(() => void init(), [init])

  return (
    <div className="flex min-h-screen flex-col md:h-screen">
      <Header />
      <DemoBanner />
      <div className="flex flex-1 flex-col md:min-h-0 md:flex-row">
        <aside className="border-b border-line md:w-56 md:shrink-0 md:overflow-y-auto md:border-r md:border-b-0">
          <LevelList />
        </aside>
        <main className="stage-glow flex-1 overflow-y-auto">
          <Stage />
        </main>
        <aside className="border-t border-line md:w-72 md:shrink-0 md:overflow-y-auto md:border-t-0 md:border-l">
          <StatusPanel />
        </aside>
      </div>
      <ReplyStrip />
      <ChatBar />
      <KeyDialog />
      <Inspector />
    </div>
  )
}
