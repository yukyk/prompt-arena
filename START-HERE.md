# Start here

This folder is a starter kit, not the app. To begin:

1. Make an empty folder (e.g. `prompt-arena`), copy everything from this kit into it (including the hidden `.claude/` folder and `.gitignore`), and run `git init`.
2. Install: Python 3.12, [uv](https://docs.astral.sh/uv/), Node 20+, the Vercel CLI (`npm i -g vercel`), and optionally Ollama.
3. Get a Google AI Studio key. Don't put it anywhere except `backend/.env` for local dev.
4. Open Claude Code in the folder and type `/next`. It reads CLAUDE.md and starts on Day 1.
5. Create a GitHub repo and link it to a new Vercel project on Day 1, so every push gets a preview deploy.

Commands in this kit: `/next` (do the next checklist item), `/check` (lint and tests), `/redteam 3` (attack level 3 and log results), `/add-level <idea>`.

Delete this file once the repo is set up.
