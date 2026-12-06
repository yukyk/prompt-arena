---
description: Run lint, types and tests for whatever changed
---
Run only what applies to the files changed since the last commit:
- backend: `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q`
- frontend: `cd frontend && npm run lint && npx tsc --noEmit && npm test -- --run`

Then grep the diff for any of these and stop if found: a hardcoded model name, a real-looking API key, `print(` of a request header, the secret placed in a response outside the breach path, `localStorage` used for the API key.
Report pass/fail in a few lines. If something fails, fix it and re-run only the failing part.
