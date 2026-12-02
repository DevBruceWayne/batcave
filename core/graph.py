"""Obsidian [[wikilink]] ve #etiket bilgi grafı motoru."""

from __future__ import annotations

import re
from pathlib import Path

from .index import INDEXED_DIRS

WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
TAG_RE = re.compile(r"(?:^|\s)#([a-zA-Z0-9çğıöşüÇĞİÖŞÜ_-]{2,32})\b")


def build_knowledge_graph(vault_dir: Path) -> dict[str, object]:
    """Vault içindeki tüm Markdown dosyalarını tarayıp geri bağlantı, kırık link ve yetim notları çıkarır."""
    root = vault_dir.resolve()
    notes: dict[str, Path] = {}
    stem_to_rel: dict[str, str] = {}

    brain_md = root / "BRAIN.md"
    if brain_md.is_file():
        notes["BRAIN.md"] = brain_md
        stem_to_rel["brain"] = "BRAIN.md"

    for folder in INDEXED_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for md in sorted(base.rglob("*.md")):
            if md.name.startswith("."):
                continue
            rel = md.relative_to(root).as_posix()
            notes[rel] = md
            stem_to_rel[md.stem.lower()] = rel
            stem_to_rel[rel[:-3].lower()] = rel

    outbound: dict[str, list[str]] = {rel: [] for rel in notes}
    inbound: dict[str, list[str]] = {rel: [] for rel in notes}
    broken_links: list[dict[str, str]] = []
    tags: dict[str, int] = {}

    for rel, path in notes.items():
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in WIKILINK_RE.finditer(text):
            raw_target = match.group(1).strip()
            key = raw_target.lower()
            resolved = stem_to_rel.get(key)
            if resolved:
                if resolved not in outbound[rel]:
                    outbound[rel].append(resolved)
                if rel not in inbound[resolved]:
                    inbound[resolved].append(rel)
            else:
                broken_links.append({"source": rel, "target": raw_target})

        for tag_match in TAG_RE.finditer(text):
            tag = tag_match.group(1).lower()
            tags[tag] = tags.get(tag, 0) + 1

    orphans = [
        rel
        for rel in notes
        if rel != "BRAIN.md" and not inbound[rel] and not outbound[rel]
    ]
    hubs = sorted(
        (
            {"note": rel, "in_degree": len(inbound[rel]), "out_degree": len(outbound[rel])}
            for rel in notes
        ),
        key=lambda x: (x["in_degree"] + x["out_degree"]),
        reverse=True,
    )[:5]

    return {
        "total_notes": len(notes),
        "total_links": sum(len(v) for v in outbound.values()),
        "broken_links": broken_links,
        "orphan_notes": orphans,
        "top_hubs": hubs,
        "top_tags": sorted(tags.items(), key=lambda kv: kv[1], reverse=True)[:10],
    }
