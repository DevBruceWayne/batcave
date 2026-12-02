"""Thin client adapter generator for Claude Code, Antigravity, Codex, and Cursor."""

from __future__ import annotations

import shutil
from pathlib import Path

from .storage import atomic_write

SHARED_RULES = """# Batcave Agent Memory & Cost-Guard Protocol

This workspace uses **Batcave** (local Markdown + SQLite FTS5 second brain, zero daemon).

## Mandatory Session Loop
1. **Start of session:** Run `python3 batcave.py brief --max-tokens 450` instead of reading raw history dumps.
2. **Lookup before guessing:** Run `python3 batcave.py recall "<topic>"` to pull only the top matching memory cards.
3. **4-Layer Cost Discipline:**
   - Reserve frontier models for architecture and hard decisions.
   - Use fast/small passes for file scanning and log triage.
   - Run deterministic local checks (`pytest`, `unittest`, `node --check`, linters) at $0 token cost.
   - Persist durable state to Markdown files in `decisions/`, `bugs/`, and `daily/` instead of inflating context.
4. **End of session:** Flush durable decisions or bug fixes with `python3 batcave.py flush --kind decision --title "..." --body "..."`.
"""


def sync_adapters(vault_dir: Path, source_root: Path) -> list[str]:
    """Generate/update thin client config files and mirror skills for major agent harnesses."""
    written: list[str] = []

    targets = (
        vault_dir / "CLAUDE.md",
        vault_dir / "AGENTS.md",
        vault_dir / ".cursor" / "rules" / "batcave.mdc",
    )
    for target in targets:
        atomic_write(target, SHARED_RULES)
        written.append(target.relative_to(vault_dir).as_posix())

    # Mirror built-in skills into .claude/skills and .agents/skills
    src_skills = source_root / "skills"
    if src_skills.is_dir():
        for dest_base in (vault_dir / ".claude" / "skills", vault_dir / ".agents" / "skills"):
            for skill_dir in sorted(src_skills.iterdir()):
                if not skill_dir.is_dir():
                    continue
                skill_md = skill_dir / "SKILL.md"
                if not skill_md.is_file():
                    continue
                dst = dest_base / skill_dir.name / "SKILL.md"
                atomic_write(dst, skill_md.read_text(encoding="utf-8"))
                written.append(dst.relative_to(vault_dir).as_posix())

    # Copy executable lifecycle hooks into .claude/hooks
    src_hooks = source_root / "hooks"
    if src_hooks.is_dir():
        dst_hooks = vault_dir / ".claude" / "hooks"
        dst_hooks.mkdir(parents=True, exist_ok=True)
        for hook_file in sorted(src_hooks.glob("*.sh")):
            dst = dst_hooks / hook_file.name
            shutil.copy2(hook_file, dst)
            dst.chmod(0o755)
            written.append(dst.relative_to(vault_dir).as_posix())

    return written
