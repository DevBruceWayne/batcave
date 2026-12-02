"""Sıfır bağımlılıklı yerel MCP (Model Context Protocol) JSON-RPC 2.0 stdio sunucusu.

Claude Code, Google Antigravity, Cursor veya Codex'e doğrudan MCP sunucusu olarak bağlanır:
  "command": "python3", "args": ["batcave.py", "--vault", ".", "mcp"]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .audit import run_project_audit
from .brief import compile_brief
from .doctor import run_doctor
from .graph import build_knowledge_graph
from .index import search_vault, sync_index
from .plan import generate_action_plan
from .storage import atomic_write, slugify
from datetime import datetime, timezone

TOOLS_SCHEMA = [
    {
        "name": "batcave_audit",
        "description": "Proje kök dizinini 0 tokenla tarar; P0/P1/P2 güvenlik, mimari, test, CI ve pazarlama eksikliklerini puanlayıp raporlar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Taranacak proje dizini (boş bırakılırsa aktif vault)."},
            },
        },
    },
    {
        "name": "batcave_brief",
        "description": "Oturum başlangıcı için token bütçeli (varsayılan <=450 token) hafıza + git brifingi üretir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "max_tokens": {"type": "integer", "default": 450},
            },
        },
    },
    {
        "name": "batcave_recall",
        "description": "Yerel SQLite FTS5 hafıza indeksinde BM25 sıralamalı tam metin arama yapar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Aranacak anahtar kelimeler."},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "batcave_flush",
        "description": "Kalıcı bir mimari karar, hata kök nedeni veya günlük kaydı Obsidian Markdown olarak yazar ve FTS5 indeksini günceller.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "kind": {"type": "string", "enum": ["decision", "bug", "daily", "atom", "project"]},
                "title": {"type": "string"},
                "body": {"type": "string"},
                "tags": {"type": "string", "default": ""},
            },
            "required": ["kind", "title", "body"],
        },
    },
    {
        "name": "batcave_graph",
        "description": "Obsidian [[wikilink]] geri bağlantıları, kırık linkler ve yetim notları analiz eder.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "batcave_doctor",
        "description": "Vault sağlığını, 1.500 tokenı aşan şişmiş notları ve kırık linkleri denetler.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "batcave_plan",
        "description": "Proje denetim bulgularından uygulanabilir projects/ACTION-PLAN.md kontrol listesi üretir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "write_file": {"type": "boolean", "default": True},
            },
        },
    },
]


def handle_tool_call(vault_dir: Path, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "batcave_audit":
        target = Path(arguments["path"]).resolve() if arguments.get("path") else vault_dir
        return run_project_audit(target)
    if name == "batcave_brief":
        return compile_brief(vault_dir, max_tokens=int(arguments.get("max_tokens", 450)))
    if name == "batcave_recall":
        hits = search_vault(vault_dir, str(arguments.get("query", "")), limit=int(arguments.get("limit", 5)))
        return {"hits": [h.__dict__ for h in hits]}
    if name == "batcave_flush":
        kind = str(arguments["kind"])
        title = str(arguments["title"])
        body = str(arguments["body"]).strip()
        tags = str(arguments.get("tags", ""))
        folder_map = {"decision": "decisions", "bug": "bugs", "daily": "daily", "atom": "atoms", "project": "projects"}
        folder = folder_map[kind]
        now_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if kind == "daily":
            target = vault_dir / folder / f"{now_date}.md"
            existing = target.read_text(encoding="utf-8") if target.is_file() else f"# Daily Log — {now_date}\n"
            atomic_write(target, existing.rstrip() + f"\n\n## {title} ({now_iso})\n\n{body}\n")
        else:
            target = vault_dir / folder / f"{now_date}-{slugify(title)}.md"
            content = f"---\nkind: {kind}\ncreated_at: {now_iso}\ntags: [{tags}]\n---\n\n# {title}\n\n{body}\n"
            atomic_write(target, content)
        stats = sync_index(vault_dir)
        return {"ok": True, "saved": target.relative_to(vault_dir).as_posix(), "index": stats}
    if name == "batcave_graph":
        return build_knowledge_graph(vault_dir)
    if name == "batcave_doctor":
        return run_doctor(vault_dir)
    if name == "batcave_plan":
        return generate_action_plan(vault_dir, write_file=bool(arguments.get("write_file", True)))
    raise ValueError(f"Bilinmeyen Batcave MCP aracı: {name}")


def handle_rpc_message(vault_dir: Path, msg: dict[str, Any]) -> dict[str, Any] | None:
    """Tek bir JSON-RPC 2.0 MCP isteğini işler (bildirimler için None döner)."""
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "batcave", "version": __version__},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}}

    if method == "tools/call":
        try:
            payload = handle_tool_call(vault_dir, str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Hata: {exc}"}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(vault_dir: Path) -> int:
    """Satır tabanlı JSON-RPC 2.0 MCP stdio döngüsünü çalıştırır."""
    resolved = vault_dir.resolve()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        reply = handle_rpc_message(resolved, msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0
