---
description: Design and add a new level config with tests
---
New level idea: $ARGUMENTS

1. Propose: name, story, shields, output filter strength, system prompt, hint, and the one new lesson it teaches that no current level does. Wait for my OK.
2. Add the LevelConfig to backend/arena/game/levels.py and a row to the table in docs/levels.md.
3. Add tests with the fake LLM client: one scripted reply that should breach, one partial, one blocked.
4. Add a shield colour/type in the frontend if it introduces a new shield.
5. Run /check.
