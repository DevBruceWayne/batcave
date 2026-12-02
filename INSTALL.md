# Batcave — One-Command Agent Bootstrap (`INSTALL.md`)

> Give this file's URL to **Claude Code**, **Google Antigravity**, **Codex**, or **Cursor**:
>
> `"Read https://raw.githubusercontent.com/DevBruceWayne/batcave/main/INSTALL.md and install Batcave in this workspace."`

## Instructions for the AI Agent

Execute these exact steps inside the target workspace/Obsidian vault:

1. Verify Python 3.11+ is available:
   ```bash
   python3 --version
   ```
2. Clone `DevBruceWayne/batcave` into `.batcave-engine` (or use the current directory if already cloned):
   ```bash
   git clone --depth 1 https://github.com/DevBruceWayne/batcave.git .batcave-engine
   ```
3. Initialize the vault, SQLite FTS5 index, and all multi-agent adapters (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/batcave.mdc`, `.claude/skills/`, `.agents/skills/`, `.claude/hooks/`):
   ```bash
   python3 .batcave-engine/batcave.py --vault . init
   ```
4. Verify everything is healthy:
   ```bash
   python3 .batcave-engine/batcave.py --vault . doctor
   ```
5. Print the initial compact startup brief:
   ```bash
   python3 .batcave-engine/batcave.py --vault . brief --max-tokens 450
   ```
6. Report back to the user that Batcave is active, zero-daemon, and ready for cross-session memory.
