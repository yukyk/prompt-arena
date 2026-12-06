---
description: Pick up the next unticked item in the CLAUDE.md build checklist and do it
---
1. Read the build checklist in CLAUDE.md and find the first unticked item. If $ARGUMENTS names an item, use that instead.
2. Read the docs that item depends on (docs/architecture.md, docs/levels.md, docs/defend-mode.md).
3. In 3–5 lines, tell me what you'll build, which files you'll touch, and what I'll learn from it. If it's shield or outcome logic, ask if I want to write it myself first; if I do, write only the tests and review my code after.
4. Build it. Tests first for anything in backend/arena/shields/ or backend/arena/game/.
5. Run the relevant checks (/check), fix failures, then tick the item in CLAUDE.md.
6. Suggest a commit message and the next item. Don't start the next item unless I say so.
