import { useEffect, useState } from 'react'
import { getHealth } from './api/client'
import type { HealthResponse } from './api/types'

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch((e: unknown) => setError(e instanceof Error ? e.message : 'unknown error'))
  }, [])

  return (
    <main className="min-h-screen grid place-items-center font-mono">
      <div className="text-center space-y-2">
        <h1 className="text-2xl">Prompt Arena</h1>
        {health && (
          <p className="text-emerald-400">
            backend ok · provider: {health.provider} · demo: {String(health.demo_available)}
          </p>
        )}
        {error && <p className="text-red-400">backend unreachable: {error}</p>}
        {!health && !error && <p className="text-slate-400">checking backend…</p>}
      </div>
    </main>
  )
}
