---
name: batcave-flush
description: Persist durable architectural decisions, bug root causes, or daily progress cards into the Batcave Obsidian vault and update the SQLite FTS5 index.
---

# Batcave Flush

Run this at the end of a meaningful task so future sessions never repeat the same investigation.

## Commands
```bash
python3 batcave.py flush --kind decision --title "Short Title" --body "Context, decision, and trade-offs." --tags "architecture"
python3 batcave.py flush --kind bug --title "Bug Root Cause" --body "Symptom, root cause, and exact fix." --tags "bugfix"
python3 batcave.py flush --kind daily --title "Milestone" --body "What shipped and what comes next."
```

## Rules
- Keep each card atomic (under 1,500 tokens).
- Never store API keys, tokens, or `.env` secrets inside vault notes.
