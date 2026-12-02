"""Token-budgeted session brief compiler to prevent context rot."""

from __future__ import annotations

from pathlib import Path

from .git_context import get_git_snapshot
from .storage import estimate_tokens


def _latest_files(folder: Path, limit: int) -> list[Path]:
    if not folder.is_dir():
        return []
    files = [p for p in folder.glob("*.md") if not p.name.startswith(".")]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return files[:limit]


def _compact_summary(path: Path, max_chars: int = 240) -> str:
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    title = lines[0].lstrip("# ").strip() if lines else path.stem
    body_lines = [ln for ln in lines[1:] if not ln.startswith("---")]
    summary = " ".join(body_lines)
    if len(summary) > max_chars:
        summary = summary[: max_chars - 3].rstrip() + "..."
    return f"- **{title}** (`{path.parent.name}/{path.name}`): {summary}" if summary else f"- **{title}** (`{path.parent.name}/{path.name}`)"


def compile_brief(vault_dir: Path, max_tokens: int = 450) -> dict[str, object]:
    """Compile a tight, high-signal session startup brief capped at max_tokens."""
    sections: list[str] = ["# Batcave Session Brief"]
    used_tokens = estimate_tokens(sections[0])

    def try_append(block: str) -> bool:
        nonlocal used_tokens
        cost = estimate_tokens(block)
        if used_tokens + cost > max_tokens:
            return False
        sections.append(block)
        used_tokens += cost
        return True

    brain_md = vault_dir / "BRAIN.md"
    if brain_md.is_file():
        raw = brain_md.read_text(encoding="utf-8", errors="replace")
        rules = [ln.strip() for ln in raw.splitlines() if ln.strip().startswith("- ")][:6]
        if rules:
            try_append("## Active Rules & Focus\n" + "\n".join(rules))

    git_snap = get_git_snapshot(vault_dir, commit_limit=3)
    if git_snap.get("is_git_repo"):
        git_lines = [
            "## Active Git State",
            f"- Branch: `{git_snap['branch']}` · Dirty files: `{git_snap['dirty_count']}`",
        ]
        for commit in git_snap.get("recent_commits", []):
            git_lines.append(f"- Commit: `{commit}`")
        try_append("\n".join(git_lines))

    for label, folder_name, limit in (
        ("## Recent Decisions", "decisions", 4),
        ("## Recent Bugfixes", "bugs", 3),
        ("## Latest Daily Logs", "daily", 2),
    ):
        files = _latest_files(vault_dir / folder_name, limit)
        if not files:
            continue
        lines = [label]
        for f in files:
            lines.append(_compact_summary(f, max_chars=180))
        if not try_append("\n".join(lines)):
            # Fall back to titles only so the brief stays within budget
            slim = [label] + [f"- `{f.parent.name}/{f.name}`" for f in files]
            try_append("\n".join(slim))

    brief_text = "\n\n".join(sections) + "\n"
    return {
        "brief": brief_text,
        "estimated_tokens": estimate_tokens(brief_text),
        "budget_tokens": max_tokens,
    }
