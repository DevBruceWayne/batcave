#!/usr/bin/env python3
"""Batcave CLI — Zero-daemon AI Second Brain & Context-Budget OS (Python 3.11+ stdlib)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from core import __version__
from core.adapters import sync_adapters
from core.audit import run_project_audit
from core.brief import compile_brief
from core.doctor import run_doctor
from core.graph import build_knowledge_graph
from core.index import INDEXED_DIRS, search_vault, sync_index
from core.mcp_server import serve_stdio
from core.plan import generate_action_plan
from core.storage import atomic_write, slugify

REPO_ROOT = Path(__file__).resolve().parent


def _now_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_init(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    vault.mkdir(parents=True, exist_ok=True)
    for folder in INDEXED_DIRS:
        (vault / folder).mkdir(parents=True, exist_ok=True)
    (vault / ".batcave").mkdir(parents=True, exist_ok=True)

    brain_path = vault / "BRAIN.md"
    if not brain_path.exists():
        tpl = REPO_ROOT / "templates" / "BRAIN.md"
        content = tpl.read_text(encoding="utf-8") if tpl.is_file() else "# BRAIN\n\n- Keep notes atomic.\n"
        atomic_write(brain_path, content)

    adapters = sync_adapters(vault, REPO_ROOT)
    idx_stats = sync_index(vault)

    out = {
        "ok": True,
        "vault": str(vault),
        "adapters_synced": len(adapters),
        "index": idx_stats,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def cmd_flush(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    kind_map = {
        "decision": "decisions",
        "bug": "bugs",
        "daily": "daily",
        "atom": "atoms",
        "project": "projects",
    }
    folder = kind_map[args.kind]
    date_str = _now_date()

    if args.kind == "daily":
        target = vault / folder / f"{date_str}.md"
        existing = target.read_text(encoding="utf-8") if target.is_file() else f"# Daily Log — {date_str}\n"
        entry = f"\n## {args.title} ({_now_iso()})\n\n{args.body.strip()}\n"
        atomic_write(target, existing.rstrip() + "\n" + entry)
    else:
        slug = slugify(args.title)
        target = vault / folder / f"{date_str}-{slug}.md"
        tags_line = ", ".join(t.strip() for t in (args.tags or "").split(",") if t.strip())
        content = (
            f"---\n"
            f"kind: {args.kind}\n"
            f"created_at: {_now_iso()}\n"
            f"tags: [{tags_line}]\n"
            f"---\n\n"
            f"# {args.title}\n\n"
            f"{args.body.strip()}\n"
        )
        atomic_write(target, content)

    idx_stats = sync_index(vault)
    print(
        json.dumps(
            {
                "ok": True,
                "saved": target.relative_to(vault).as_posix(),
                "index": idx_stats,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def cmd_recall(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    hits = search_vault(vault, args.query, limit=args.limit)
    if args.json:
        print(json.dumps([h.__dict__ for h in hits], indent=2, ensure_ascii=False))
        return 0

    if not hits:
        print("No matching memory cards found.")
        return 0

    for i, h in enumerate(hits, start=1):
        print(f"{i}. [{h.category}] {h.title} ({h.rel_path})")
        print(f"   {h.snippet}")
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    res = compile_brief(vault, max_tokens=args.max_tokens)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(res["brief"], end="")
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    adapters = sync_adapters(vault, REPO_ROOT)
    idx_stats = sync_index(vault)
    print(json.dumps({"ok": True, "adapters": adapters, "index": idx_stats}, indent=2, ensure_ascii=False))
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    report = run_doctor(vault)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "healthy" else 1


def cmd_audit(args: argparse.Namespace) -> int:
    target = Path(args.path or args.vault).resolve()
    report = run_project_audit(target)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["summary"]["P0_kritik"] == 0 else 2

    print(f"Batcave Proje Denetimi — {report['project']}")
    print(f"Algılanan Stack : {', '.join(report['stack'])}")
    print(f"Taranan Dosya   : {report['files_scanned']}")
    print(f"Sağlık Puanı    : {report['health_score']}/100")
    s = report["summary"]
    print(f"Bulgular        : P0 Kritik={s['P0_kritik']} | P1 Önemli={s['P1_onemli']} | P2 İyileştirme={s['P2_iyilestirme']}")
    if not report["findings"]:
        print("\nTebrikler! Kritik veya önemli bir eksiklik bulunmadı.")
        return 0

    print("\nÖncelikli Eylem Planı:")
    for idx, item in enumerate(report["findings"], start=1):
        print(f"{idx}. [{item['severity']} · {item['area'].upper()}] {item['title']}")
        print(f"   Çözüm : {item['fix']}")
        print(f"   Skill : {item['skill']}")
    return 0 if s["P0_kritik"] == 0 else 2


def cmd_graph(args: argparse.Namespace) -> int:
    vault = Path(args.vault).resolve()
    graph = build_knowledge_graph(vault)
    print(json.dumps(graph, indent=2, ensure_ascii=False))
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    target = Path(args.path or args.vault).resolve()
    res = generate_action_plan(target, write_file=not args.stdout)
    if args.stdout:
        print(res["markdown"], end="")
    else:
        print(
            json.dumps(
                {
                    "ok": res["ok"],
                    "health_score": res["health_score"],
                    "findings_count": res["findings_count"],
                    "saved": res["saved"],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    return serve_stdio(Path(args.vault).resolve())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="batcave",
        description="Batcave — Local-first AI Second Brain & Context-Budget OS",
    )
    parser.add_argument("--version", action="version", version=f"batcave {__version__}")
    parser.add_argument("--vault", default=".", help="Path to the Obsidian / project vault (default: current directory)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize Batcave folders, adapters, and SQLite FTS5 index")
    p_init.set_defaults(func=cmd_init)

    p_flush = sub.add_parser("flush", help="Persist a structured decision, bugfix, atom, or daily log")
    p_flush.add_argument("--kind", choices=("decision", "bug", "daily", "atom", "project"), required=True)
    p_flush.add_argument("--title", required=True)
    p_flush.add_argument("--body", required=True)
    p_flush.add_argument("--tags", default="")
    p_flush.set_defaults(func=cmd_flush)

    p_recall = sub.add_parser("recall", help="Search the SQLite FTS5 memory index with BM25 ranking")
    p_recall.add_argument("query")
    p_recall.add_argument("--limit", type=int, default=5)
    p_recall.add_argument("--json", action="store_true")
    p_recall.set_defaults(func=cmd_recall)

    p_brief = sub.add_parser("brief", help="Compile a token-budgeted session startup brief")
    p_brief.add_argument("--max-tokens", type=int, default=450)
    p_brief.add_argument("--json", action="store_true")
    p_brief.set_defaults(func=cmd_brief)

    p_sync = sub.add_parser("sync", help="Re-index Markdown files and sync multi-agent adapters")
    p_sync.set_defaults(func=cmd_sync)

    p_doc = sub.add_parser("doctor", help="Audit vault health, context bloat, and index integrity")
    p_doc.set_defaults(func=cmd_doctor)

    p_audit = sub.add_parser("audit", help="Scan any project root for P0/P1/P2 security, architecture, test, AI & launch gaps")
    p_audit.add_argument("path", nargs="?", default=None, help="Target project directory (defaults to --vault)")
    p_audit.add_argument("--json", action="store_true", help="Output structured JSON report")
    p_audit.set_defaults(func=cmd_audit)

    p_graph = sub.add_parser("graph", help="Analyze Obsidian [[wikilink]] backlinks, broken links, and orphan notes")
    p_graph.set_defaults(func=cmd_graph)

    p_plan = sub.add_parser("plan", help="Generate prioritized projects/ACTION-PLAN.md checklist from project audit")
    p_plan.add_argument("path", nargs="?", default=None, help="Target project directory (defaults to --vault)")
    p_plan.add_argument("--stdout", action="store_true", help="Print Markdown plan to stdout without writing file")
    p_plan.set_defaults(func=cmd_plan)

    p_mcp = sub.add_parser("mcp", help="Run zero-dependency JSON-RPC 2.0 MCP server over stdio")
    p_mcp.set_defaults(func=cmd_mcp)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
