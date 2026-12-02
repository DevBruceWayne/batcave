"""Vault health diagnostics: context bloat, missing files, and stale index detection."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .graph import build_knowledge_graph
from .index import INDEXED_DIRS
from .storage import estimate_tokens

BLOAT_TOKEN_THRESHOLD = 1500


def run_doctor(vault_dir: Path) -> dict[str, object]:
    issues: list[str] = []
    warnings: list[str] = []
    total_notes = 0
    total_tokens = 0
    bloated_files: list[dict[str, object]] = []

    if not (vault_dir / "BRAIN.md").is_file():
        issues.append("Missing BRAIN.md in vault root. Run `python3 batcave.py init`.")

    for folder in INDEXED_DIRS:
        p = vault_dir / folder
        if not p.is_dir():
            warnings.append(f"Missing folder `{folder}/`.")
            continue
        for md in sorted(p.rglob("*.md")):
            total_notes += 1
            text = md.read_text(encoding="utf-8", errors="replace")
            toks = estimate_tokens(text)
            total_tokens += toks
            if toks > BLOAT_TOKEN_THRESHOLD:
                bloated_files.append(
                    {"path": md.relative_to(vault_dir).as_posix(), "estimated_tokens": toks}
                )

    if bloated_files:
        warnings.append(
            f"{len(bloated_files)} note(s) exceed {BLOAT_TOKEN_THRESHOLD} tokens; split them into atomic cards to avoid context rot."
        )

    db_path = vault_dir / ".batcave" / "index.db"
    indexed_count = 0
    if not db_path.is_file():
        issues.append("SQLite FTS5 index missing (`.batcave/index.db`). Run `python3 batcave.py sync`.")
    else:
        with sqlite3.connect(str(db_path)) as conn:
            row = conn.execute("SELECT COUNT(*) FROM docs").fetchone()
            indexed_count = int(row[0]) if row else 0

    for adapter in ("CLAUDE.md", "AGENTS.md"):
        if not (vault_dir / adapter).is_file():
            warnings.append(f"Client adapter `{adapter}` not synced. Run `python3 batcave.py sync`.")

    graph = build_knowledge_graph(vault_dir)
    broken_links = graph["broken_links"]
    if broken_links:
        warnings.append(f"{len(broken_links)} broken [[wikilink]](s) detected in vault.")

    status = "healthy" if not issues else "needs_attention"
    return {
        "status": status,
        "total_notes": total_notes,
        "indexed_docs": indexed_count,
        "total_estimated_tokens": total_tokens,
        "bloated_files": bloated_files,
        "broken_links": broken_links,
        "orphan_notes_count": len(graph["orphan_notes"]),
        "issues": issues,
        "warnings": warnings,
    }
