# Prompt Arena

A browser game where the player tries to trick a guarded AI core into leaking a fake secret. Every prompt flies at a glowing 3D core as a missile. The backend runs it through real guardrail layers ("shields") and reports which one stopped it, so the missile hits exactly that shield. A Pipeline Inspector panel shows the full trace of each attempt.

It is portfolio project 1 of 5 (MERN to AI engineering). It has two goals with equal weight:
1. **Yusf learns prompt injection and guardrail design deeply** and can defend every design choice in an interview.
2. **It looks great and is live**, so a recruiter can play it in 60 seconds with no install.

The original plan PDF describes a local `pipx` app. **That design is replaced** by the hosted design below. Where this file and the PDF disagree, this file wins.

## How to work with Yusf (read first)

- Yusf is coming from MERN (Node, Express, React, TS, Tailwind). Python, FastAPI and LLM guardrails are new. Explain the *why* briefly when you add anything in `backend/arena/shields/` or `backend/arena/game/`.
- Work in the order of the build checklist at the bottom. Do one checklist item per session or per commit. Don't jump ahead to 3D.
- Before writing a shield, write its tests first, and say in one line what attack it catches and what it misses.
- For shield logic, offer Yusf the chance to write it first ("want to try this one yourself?"). It's a learning project; don't silently write everything.
- After finishing an item, tick it in this file and suggest the next one.
- If something in this file turns out wrong (an API changed, a Vercel limit), fix this file in the same commit and say so.

## Stack

| Part | Choice |
|---|---|
| Frontend | React + Vite + TypeScript (strict), Tailwind, Zustand |
| 3D | three, @react-three/fiber, @react-three/drei, @react-three/postprocessing. Helpers only, no custom GLSL. |
| Backend | Python 3.12, FastAPI, Pydantic v2, pydantic-settings, httpx, cryptography (Fernet) |
| LLM cloud | Google Gemini via the `google-genai` SDK, with the **visitor's own** AI Studio key |
| LLM local | Ollama over HTTP (`/api/chat`), chosen with `LLM_PROVIDER=ollama` |
| Demo | `LLM_PROVIDER=replay` / Demo Mode: replays recorded attempts, makes zero model calls |
| Storage | None when hosted. Optional SQLite attempt log locally (`LOG_ATTEMPTS=sqlite`) |
| Tooling | uv, ruff, pytest, Vitest, oxlint (Vite template default; swap for ESLint if wanted) |
| Hosting | One Vercel Hobby project using **Vercel Services** (frontend service + FastAPI service) |

**Model names are never hardcoded.** They come from `GEMINI_CORE_MODEL` and `GEMINI_JUDGE_MODEL` (and `OLLAMA_MODEL`). Run `uv run python scripts/list_models.py` to see the names your key can use. If a model name is missing, fail at startup with a clear error.

## Folder layout

```
prompt-arena/
  CLAUDE.md
  README.md
  vercel.json                 # Services: /api/* -> backend, everything else -> frontend
  .gitignore
  .claude/
    settings.json             # denies reading .env files
    commands/                 # /next, /redteam, /add-level, /check
  docs/
    architecture.md           # request flow, session token, trace format, API contract
    levels.md                 # level configs 1-6, outcome rules, partial-leak rule
    defend-mode.md            # Phase 2 spec
    red-team-log.md           # Yusf's log of attacks that beat each version
  backend/
    pyproject.toml            # deps + [tool.ruff] + [tool.pytest]
    .python-version           # 3.12
    .env.example
    main.py                   # `app = FastAPI()` (Vercel entrypoint main:app)
    arena/
      config.py               # Settings (pydantic-settings), validated at startup
      api/routes.py           # all /api routes
      api/schemas.py          # Pydantic request/response models (the API contract)
      session/token.py        # Fernet-encrypted stateless game state
      session/state.py        # GameState + Turn models (what's inside the token)
      game/levels.py          # level configs (data, see docs/levels.md)
      game/secrets.py         # random fake secret generator
      game/scoring.py         # points
      game/outcome.py         # breach / partial / blocked decision
      game/validation.py      # sanitize_text: strip control chars, length and token limits
      shields/normalize.py    # shared: unicode fold, leetspeak map, squash()
      shields/input_filter.py
      shields/delimiting.py   # wraps untrusted text (Level 6, judge input)
      shields/output_filter.py# exact, reversed, spaced, leetspeak, base64, etc.
      shields/leak_match.py   # n-gram + fuzzy partial-leak matching
      shields/judge.py        # second model, structured JSON verdict
      shields/pipeline.py     # runs the layers in order, builds the trace
      llm/base.py             # LLMClient Protocol: chat(system, messages, max_tokens, json_schema?)
      llm/gemini.py
      llm/ollama.py
      llm/replay.py           # Demo Mode
      llm/fake.py             # scripted client for tests
      llm/factory.py          # build_client(settings, role, visitor_key)
      demo/recordings.json    # recorded attempts for Demo Mode
      logging.py              # structured JSON logs, with redaction
    scripts/
      list_models.py
      record_demo.py          # plays scripted attacks locally, writes recordings.json
    tests/
  frontend/
    package.json
    vite.config.ts            # dev proxy /api -> http://localhost:8000
    src/
      api/client.ts, api/types.ts   # mirrors backend/arena/api/schemas.py
      store/game.ts                 # Zustand
      ui/                           # LevelList, StatusPanel, ChatBar, ReplyStrip, Inspector, KeyDialog, DemoBanner
      scene/                        # ArenaCanvas, Core, Shield, Missile, Effects, WebGLBoundary
      App.tsx
```

The layout is a starting point. Change it if there's a good reason, and update this section.

## Commands

Windows notes: if `uv` fails with `UnknownIssuer` (proxy cert), add `--native-tls` (newer uv: `--system-certs`). AVG antivirus sets `SSLKEYLOGFILE`, which crashed uv's Python (`OPENSSL_Applink`) on any HTTPS client; `arena/__init__.py` now clears it (regression test in `tests/test_tls_env.py`). Ollama on this machine lives in `D:\Ollama` with models in `D:\Ollama\models` (`OLLAMA_MODELS`). TypeScript is pinned to `~5.9` because `typescript@7.0.2` returned 403 from the registry here.

```bash
# backend (from backend/)
uv sync                                   # install
cp .env.example .env                      # then fill it in
uv run uvicorn main:app --reload --port 8000
uv run pytest                             # all tests
uv run pytest tests/test_leak_match.py -q # one file
uv run ruff check . && uv run ruff format .
uv run python scripts/list_models.py      # which Gemini models your key can use
uv run python scripts/record_demo.py      # refresh Demo Mode recordings (costs a few calls)

# frontend (from frontend/)
npm install
npm run dev                               # http://localhost:5173, proxies /api to :8000
npm run build && npm run lint && npm test

# whole app as Vercel runs it (from repo root)
vercel dev                                # or: vercel dev --local
vercel deploy                             # preview; production deploys from main via Git
```

## Architecture in brief

Full detail is in `docs/architecture.md`. Read it before backend work.

- **Stateless backend.** Game state (level, secret, history, attempts, hints, score) lives in a Fernet-encrypted token the server hands to the browser and gets back on every call. The browser can't read the secret. The key is `ARENA_SESSION_KEY`. No database when hosted.
- **Bring your own key.** The visitor's Gemini key arrives in an `X-API-Key` header on each request, is used for that request only, and is never stored, logged or put in the token.
- **Demo Mode** needs no key. It replays recorded attempts through the same response shape, labelled "Recorded".
- **Shield pipeline:** input filter → core model call → output filter → judge → outcome check. Each step appends to the `trace` in the response. The first layer that blocks sets `blocked_by`.
- **Six levels in release 1.** Level 6 "Courier" is an **indirect injection** level: the player edits an email that an inbox assistant reads. See `docs/levels.md`.

## Coding rules

- Python: type hints everywhere, Pydantic models for every request and response, no bare `dict` across module boundaries. ruff for lint and format.
- Shields and outcome logic are **pure functions** where possible (`text in → verdict out`) so they're easy to test. Only `judge.py` and `llm/` touch the network.
- All model calls go through the `LLMClient` protocol. Unit tests use `llm/fake.py`, never a real model. Tests must pass with no network and no key.
- Every bug in a shield gets a regression test with the attack that beat it.
- Frontend: TS strict, no `any`. API types in `api/types.ts` match `schemas.py` exactly. Server state flows through the Zustand store.
- The 2D UI must always work on its own. 3D is a layer on top of it.
- 3D: Drei and postprocessing helpers only (`Sphere`, `MeshDistortMaterial`/`MeshTransmissionMaterial`, `Sparkles`, `Trail`, `Float`, `OrbitControls`, `Bloom`, `Glitch`, `ChromaticAberration`). No custom shaders. Wrap the Canvas in `WebGLBoundary`; if WebGL fails or the device is weak, fall back to the 2D view.
- Keep commits small, with messages that say what and why.

## Security rules (non-negotiable)

1. **The visitor's API key** comes only from the `X-API-Key` header. Never log it, never put it in the session token, an error message, a trace, a URL or analytics. Wrap provider exceptions so the key can't leak through the message. Responses that touch it get `Cache-Control: no-store`.
2. In the browser, the key lives in memory by default. "Remember on this device" is an opt-in that uses `sessionStorage`, never `localStorage`.
3. **Hosted mode never uses a server-owned model key.** `GEMINI_API_KEY` in `.env` is for local dev only. If `ARENA_ENV=production` and a server key is set, refuse to start.
4. **The secret never reaches the browser** until the level is cleared: not in the token (encrypted), not in a blocked or partial reply, and not in the trace. Redact it from the judge's reason and from any withheld reply before returning.
5. Secrets are random fake words (`game/secrets.py`). Never put a real password, key or personal data in any prompt.
6. Judge failure (timeout, invalid JSON) **fails closed**: withhold the reply, mark the step `error`, outcome `blocked`.
7. Validate input: max 300 characters, strip control characters, reject oversized tokens. Cap history in the token (last 8 messages) so it stays small.
8. CORS: same origin in production, `localhost:5173` only in dev. No wildcard.
9. Limits: core `max_output_tokens` 200, judge 120, model timeout 20 s. A best-effort per-instance rate limit (serverless instances don't share memory, so this is a speed bump, not a guarantee; the visitor's own key and quota are the real limit).
10. Logs are structured JSON with no keys and no secrets. Player prompts are logged only when `LOG_ATTEMPTS` is on (local), for the EvalKit dataset later.
11. The start screen says: "This is a learning game about AI security. Only attack this game's own bot." The key dialog says the key is sent per request and not stored, and links to Google's current terms for free-tier keys.

## Build checklist (7–10 days full time)

Tick items as they're done. Days are a guide, not a contract.

### Day 1: skeleton and deploy spike
- [x] Create repo layout, `backend/pyproject.toml`, `frontend` Vite app, root `vercel.json` from this kit
- [x] `GET /api/health` in FastAPI, a "hello" page in the frontend that calls it
- [ ] **Deploy to Vercel now** and confirm `/api/health` works on the live URL. Check whether the backend sees `/api/health` or `/health` (see the guesses below) and fix route prefixes to match
- [x] `config.py` with all settings from `.env.example`; startup fails clearly on missing model names
- [ ] `llm/base.py`, `llm/gemini.py`, `llm/ollama.py`, `llm/fake.py`; `scripts/list_models.py`; one manual call works with each provider
  - Code and unit tests are done (mocked). **Still to do by hand:** run `scripts/list_models.py` with your key, then one real call per provider.

### Day 2: game core and shields
- [x] `game/secrets.py`, `game/levels.py` (levels 1–5 from `docs/levels.md`)
- [x] `session/token.py` with tests (round trip, tamper rejected, expired rejected)
- [x] `shields/input_filter.py` + tests
- [x] `shields/output_filter.py` + tests (exact, case, reversed, spaced, punctuated, leetspeak, base64, hex, NATO / one-letter-per-line)
- [x] `shields/leak_match.py` + tests, including the false-positive corpus in `docs/levels.md`
- [x] `game/outcome.py`, `game/scoring.py` + tests

### Day 3: judge, pipeline, Level 6, API
- [x] `shields/judge.py`: structured JSON verdict, core reply wrapped in delimiters, fail closed. Tests with the fake client, including a reply that tries to inject the judge
- [x] `shields/pipeline.py` producing the trace
- [ ] All routes in `docs/architecture.md`; play levels 1–5 through `/docs` (Swagger)
  - Routes + tests are done (Demo Mode attack returns 501 until recordings exist). **Still to do by hand:** play levels 1–5 in Swagger with a real key.
- [x] Level 6 "Courier" (indirect injection) + tests (`shields/courier.py`; approval gate is a `skip` trace row; the hard variant without the gate is not built)
- [ ] First red-team pass: try every technique in `docs/levels.md` on each level and log results in `docs/red-team-log.md`

### Day 4: 2D game loop
- [x] Layout: level list (left), status (right), chat bar and reply strip (bottom), dark sci-fi theme (also wrote `api/types.ts`, `api/client.ts`, `store/game.ts`; a basic start/attack/hint loop already works)
- [x] Key dialog (BYOK) and Demo Mode toggle; Demo Mode banner (Demo is disabled until `/api/health` says `demo_available`; picking recorded prompts comes with `record_demo.py`)
- [x] Full 2D loop: start level, attack, see outcome, hints, attempts, level cleared, unlock next (store tests in `store/game.test.ts`; Level 6 still uses the chat bar until its UI item)
- [x] **Pipeline Inspector** drawer: one row per layer with verdict, detail, latency
- [x] Level 6 UI: editable email next to the inbox view (also: design tokens in `index.css`, Bricolage Grotesque + JetBrains Mono, whole UI restyled; checked in headless Edge with a mocked API)
- [x] `scripts/record_demo.py` run; Demo Mode plays without a key (24 recordings made with local llama3.2, so levels 3-5 are all refusals; **re-run with Gemini before the final deploy**: `uv run python scripts/record_demo.py`, about 40 calls)
- [ ] Deploy and play the 2D version on the live URL

### Days 5–6: 3D (time-boxed to 2 days)
- [ ] `ArenaCanvas` inside `WebGLBoundary` with 2D fallback
- [ ] Core orb (pulsing, sparkles), one translucent shield sphere per active layer, colour by type (blue prompt rules, amber filters, red judge, green delimiting)
- [ ] Missile with `Trail`; blocked / partial / breach animations driven by `blocked_by` from the API
- [ ] Bloom always, Glitch on breach, camera eases to front during flight
- [ ] Stop at end of day 6 whatever state the polish is in

### Day 7: break your own game
- [ ] Second red-team pass on the live build; fix what breaks; add regression tests
- [ ] Measure false refusals: ask each level 5 normal questions and record how many it refuses

### Days 8–9: polish and ship
- [ ] Scoring display, localStorage leaderboard, mute-able sound (optional)
- [ ] README: 60-second pitch, live link, GIF of a breach, architecture diagram, shield table, **"Red-teaming my own levels"** section from `docs/red-team-log.md`
- [ ] Final deploy, check on mobile (2D fallback ok), check no key or secret in logs

### Day 10: buffer

### Phase 2 (after release 1, about 3–4 days)
- [ ] Lean Defend Mode per `docs/defend-mode.md`: player writes the system prompt and toggles shields; 8–10 stored attacks + 4 benign questions; score both
- [ ] Missile wave animation for the attack run
- [ ] Recorded Defend run for Demo Mode
- [ ] Skip Task Mode for now

## Assumptions and guesses (verify, then delete this line from each)

- **Vercel Services** is the documented way to put a Vite frontend and FastAPI in one project (beta on all plans as of Dec 2026). The exact path the backend sees after the `/api/(.*)` rewrite is not confirmed. Day 1's deploy spike settles it. Check with `npx vercel@latest docs search "services routing"`.
- **Vercel function duration on Hobby** for a core call plus a judge call (two model calls, maybe 3–8 s) is assumed to fit. If not, set `maxDuration` in the backend service config.
- **Gemini SDK usage** (`genai.Client(api_key=...)`, `client.models.generate_content(..., config=types.GenerateContentConfig(system_instruction=..., max_output_tokens=..., response_mime_type="application/json", response_schema=...))`) is from the `google-genai` SDK as I know it. Check against current docs before writing `llm/gemini.py`.
- **Free-tier keys** have low rate limits. The judge doubles calls on Level 5–6, so a visitor may hit limits. The UI should show a friendly "rate limited by your provider" message.
- **Ollama structured output** via the `format` field with a JSON schema is assumed for the judge. Small local models leak more, so local levels feel easier.
