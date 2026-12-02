---
name: batcave-recall
description: Search the local Batcave SQLite FTS5 memory vault for past decisions, bugfixes, and architecture rules before guessing.
---

# Batcave Recall

Use this skill whenever you need prior project decisions, past error fixes, or architecture constraints without reading raw session transcripts.

## Command
```bash
python3 batcave.py recall "<keywords>" --limit 5
```

## Rules
1. Query specific nouns (file names, error codes, module names).
2. Read only the top 1-3 returned Markdown cards instead of scanning the entire vault.
