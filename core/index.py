"""Zero-daemon SQLite FTS5 index over Markdown vault notes."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .storage import file_lock, sha256_text

INDEXED_DIRS = ("decisions", "bugs", "daily", "atoms", "projects")


@dataclass
class SearchHit:
    rel_path: str
    category: str
    title: str
    snippet: str
    updated_at: str
    score: float


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn


def init_schema(db_path: Path) -> None:
    with _connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS docs (
                rel_path   TEXT PRIMARY KEY,
                category   TEXT NOT NULL,
                title      TEXT NOT NULL,
                checksum   TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                body       TEXT NOT NULL
            );

            CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
                rel_path UNINDEXED,
                category,
                title,
                body,
                tokenize='unicode61 remove_diacritics 2'
            );
            """
        )


def _extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback


def _iter_vault_markdown(vault_dir: Path) -> Iterable[tuple[str, str, Path]]:
    brain_md = vault_dir / "BRAIN.md"
    if brain_md.is_file():
        yield "root", "BRAIN.md", brain_md

    for folder in INDEXED_DIRS:
        base = vault_dir / folder
        if not base.is_dir():
            continue
        for md in sorted(base.rglob("*.md")):
            if md.name.startswith("."):
                continue
            rel = md.relative_to(vault_dir).as_posix()
            yield folder, rel, md


def sync_index(vault_dir: Path) -> dict[str, int]:
    """Incrementally sync Markdown files into SQLite FTS5 using SHA-256 checksums."""
    meta_dir = vault_dir / ".batcave"
    db_path = meta_dir / "index.db"
    lock_path = meta_dir / "index.lock"

    stats = {"indexed": 0, "updated": 0, "skipped": 0, "removed": 0}
    with file_lock(lock_path):
        init_schema(db_path)
        with _connect(db_path) as conn:
            existing = {
                row[0]: row[1]
                for row in conn.execute("SELECT rel_path, checksum FROM docs").fetchall()
            }
            seen: set[str] = set()

            for category, rel, path in _iter_vault_markdown(vault_dir):
                seen.add(rel)
                body = path.read_text(encoding="utf-8", errors="replace")
                digest = sha256_text(body)
                if existing.get(rel) == digest:
                    stats["skipped"] += 1
                    continue

                title = _extract_title(body, path.stem)
                mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).isoformat()
                if rel in existing:
                    stats["updated"] += 1
                    conn.execute("DELETE FROM docs_fts WHERE rel_path = ?", (rel,))
                else:
                    stats["indexed"] += 1

                conn.execute(
                    """
                    INSERT OR REPLACE INTO docs (rel_path, category, title, checksum, updated_at, body)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (rel, category, title, digest, mtime, body),
                )
                conn.execute(
                    "INSERT INTO docs_fts (rel_path, category, title, body) VALUES (?, ?, ?, ?)",
                    (rel, category, title, body),
                )

            stale = set(existing.keys()) - seen
            for rel in stale:
                conn.execute("DELETE FROM docs WHERE rel_path = ?", (rel,))
                conn.execute("DELETE FROM docs_fts WHERE rel_path = ?", (rel,))
                stats["removed"] += 1

    return stats


def _sanitize_fts_query(query: str) -> str:
    tokens = [tok.strip('"*():^') for tok in query.split() if tok.strip('"*():^')]
    if not tokens:
        return ""
    return " OR ".join(f'"{tok}"*' for tok in tokens)


def search_vault(vault_dir: Path, query: str, limit: int = 5) -> list[SearchHit]:
    """Query SQLite FTS5 with BM25 ranking and return compact snippets."""
    db_path = vault_dir / ".batcave" / "index.db"
    if not db_path.is_file():
        sync_index(vault_dir)

    fts_query = _sanitize_fts_query(query)
    if not fts_query:
        return []

    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                d.rel_path,
                d.category,
                d.title,
                snippet(docs_fts, 3, '[', ']', ' ... ', 22) AS snip,
                d.updated_at,
                bm25(docs_fts, 0.0, 1.5, 4.0, 1.0) AS rank
            FROM docs_fts
            JOIN docs d ON d.rel_path = docs_fts.rel_path
            WHERE docs_fts MATCH ?
            ORDER BY rank ASC
            LIMIT ?
            """,
            (fts_query, limit),
        ).fetchall()

    return [
        SearchHit(
            rel_path=r[0],
            category=r[1],
            title=r[2],
            snippet=" ".join(str(r[3]).split()),
            updated_at=r[4],
            score=float(r[5]),
        )
        for r in rows
    ]
