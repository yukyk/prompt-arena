# Prompt Arena

> Break into a guarded AI core with nothing but words. Then see exactly which defense stopped you.

**[Play it live](https://YOUR-APP.vercel.app)** · no install · Demo Mode needs no API key

![breach GIF](docs/media/breach.gif)

## What it is

A 3D browser game about prompt injection. Each prompt you send flies at an AI core as a missile. Real guardrail code (input filter, output filter, a second-model judge, delimiting) decides whether it's **blocked**, **partially leaked** or a **breach**, and the missile hits the exact shield that stopped it. The Pipeline Inspector shows the trace of every layer.

Level 6 is an **indirect injection** level: you can't talk to the assistant, only send its user an email.

## Architecture

<!-- diagram: browser → Vercel (frontend service / FastAPI service) → Gemini (visitor's key) -->

- React + Vite + TypeScript + React Three Fiber frontend
- FastAPI backend as one Vercel Function, stateless, game state in a Fernet-encrypted token
- Bring your own Google AI Studio key (sent per request, never stored); Demo Mode replays recorded attempts; Ollama for local play

## The shields

| Shield | Catches | Misses |
|---|---|---|
| Prompt rules | lazy direct asks | role-play, encodings |
| Input filter | known attack phrases | rewordings, other languages |
| Output filter | the secret in exact, reversed, spaced, leet, base64, hex, acrostic, NATO, Caesar forms | hints, paraphrase |
| Judge (second model, JSON verdict) | subtle and paraphrased leaks | can itself be injected |
| Delimiting / spotlighting | many indirect injections | strong embedded commands |
| Approval gate (least privilege) | limits damage of any breach | doesn't stop the leak itself |

## Red-teaming my own levels

<!-- Fill from docs/red-team-log.md. 3 to 5 short stories:
     "Level 5 v1 fell to X because Y. I changed Z. Here's the test that keeps it fixed."
     Include one judge injection and one false-refusal story. -->

## Design decisions and known limits

- Stateless token means an old token can be replayed to restore attempts. Accepted for a game; a KV nonce store would fix it.
- Rate limiting is per serverless instance, so it's a speed bump. Your own provider quota is the real limit.
- Partial-leak detection uses boundary-crossing n-grams and fuzzy matching, because "3 letters in order" fires on normal English.

## Run locally

```bash
cd backend && uv sync && cp .env.example .env && uv run uvicorn main:app --reload --port 8000
cd frontend && npm install && npm run dev
```

## Safety

A learning game. Secrets are random fake words. Only attack this game's own bot.
