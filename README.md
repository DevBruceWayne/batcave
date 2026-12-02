# Batcave

**Your local-first AI Second Brain & Context-Budget OS in one command.**
Open-source **Obsidian + SQLite FTS5** persistent memory for **Claude Code**, **Google Antigravity**, **Codex**, and **Cursor** — with **zero daemons**, **zero external dependencies**, and built-in **token-budget protection**.

---

## Why Batcave?

Every AI coding agent hits the same two walls:
1. **Session Amnesia:** Every fresh chat forgets your architectural decisions, past bug fixes, and repo rules.
2. **Context Rot & Token Bloat:** Dumping raw transcripts or 50 Markdown files into the prompt spikes latency, degrades reasoning, and burns API quota.

**Batcave** solves both with a pure Python 3.11+ stdlib engine:
- **Markdown as Source of Truth (Obsidian-ready):** Human-readable files in `decisions/`, `bugs/`, `daily/`, `atoms/`, and `projects/`.
- **Zero-Daemon SQLite FTS5 Index:** Incremental SHA-256 checksum sync + BM25 ranked full-text recall in milliseconds. Zero background RAM consumption.
- **Hard Token-Budget Briefs (`brief --max-tokens 450`):** Every new session starts with a razor-sharp <=450-token briefing instead of raw history dumps.
- **Atomic & Concurrent-Safe:** `tmp + fsync + os.replace` writes and `flock` locking so parallel tool runs never corrupt your vault.
- **One Engine, Four Agent Harnesses (`sync`):** Automatically generates and mirrors rules, skills, and lifecycle hooks for **Claude Code**, **Google Antigravity**, **Codex**, and **Cursor**.

---

## One-Command Agent Setup

Paste this single line into **Claude Code**, **Google Antigravity**, **Codex**, or **Cursor**:

```text
Read https://raw.githubusercontent.com/DevBruceWayne/batcave/main/INSTALL.md and install Batcave in this workspace.
```

*(Türkçe kullanım: `https://raw.githubusercontent.com/DevBruceWayne/batcave/main/INSTALL.md dosyasını oku ve Batcave sistemini bu klasöre kur.`)*

---

## Manual Quickstart (Zero `pip install`)

```bash
git clone https://github.com/DevBruceWayne/batcave.git
cd batcave

# 1. Initialize vault, multi-agent adapters, and SQLite FTS5 index
python3 batcave.py --vault ./my-vault init

# 2. Persist an architectural decision or bugfix
python3 batcave.py --vault ./my-vault flush \
  --kind decision \
  --title "Use SQLite FTS5 over vector server" \
  --body "Zero daemon RAM overhead on 16GB laptops and instant deterministic BM25 recall." \
  --tags "architecture,memory"

# 3. Recall relevant memory cards in milliseconds
python3 batcave.py --vault ./my-vault recall "SQLite RAM"

# 4. Generate a <=450-token session startup brief
python3 batcave.py --vault ./my-vault brief --max-tokens 450

# 5. Audit vault health and catch context bloat (>1,500 token notes)
python3 batcave.py --vault ./my-vault doctor
```

---

## Architecture

```text
Obsidian Vault (Markdown Source of Truth)
 ├── BRAIN.md                # Active rules & vault map
 ├── decisions/              # Architectural Decision Records
 ├── bugs/                   # Root causes & permanent fixes
 ├── daily/                  # Daily structured logs
 ├── atoms/                  # Reusable engineering patterns
 └── .batcave/index.db       # SQLite FTS5 WAL index (SHA-256 incremental)
         │
         ▼
   batcave.py (Pure Python 3.11+ stdlib, 0 deps, 0 daemon)
    ├── init / sync          # Generates CLAUDE.md, AGENTS.md, .cursor/rules, skills, hooks
    ├── flush                # Atomic write (fsync + replace) + flock + index update
    ├── recall               # BM25 ranked FTS5 search with compact snippets
    ├── brief                # Token-budgeted startup brief (<=450 tokens)
    └── doctor               # Detects bloated notes, stale index, missing adapters
```

---

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Built by DevBruceWayne

- GitHub: [github.com/DevBruceWayne](https://github.com/DevBruceWayne)
- X: [@DevBruceWayne](https://x.com/DevBruceWayne)
- YouTube: [@devbrucewayneai](https://www.youtube.com/@devbrucewayneai)

Licensed under the [MIT License](LICENSE).
