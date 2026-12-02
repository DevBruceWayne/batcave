"""Automated unit tests for Batcave local-first memory & context-budget engine."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI = REPO_ROOT / "batcave.py"


def run_cli(vault: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), "--vault", str(vault), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class BatcaveEndToEndTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_init_creates_vault_adapters_and_index(self) -> None:
        res = run_cli(self.vault, "init")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"])
        self.assertTrue((self.vault / "BRAIN.md").is_file())
        self.assertTrue((self.vault / "CLAUDE.md").is_file())
        self.assertTrue((self.vault / "AGENTS.md").is_file())
        self.assertTrue((self.vault / ".cursor" / "rules" / "batcave.mdc").is_file())
        self.assertTrue((self.vault / ".batcave" / "index.db").is_file())
        self.assertTrue((self.vault / ".claude" / "skills" / "batcave-recall" / "SKILL.md").is_file())
        self.assertTrue((self.vault / ".agents" / "skills" / "batcave-flush" / "SKILL.md").is_file())
        for skill in (
            "batcave-project-audit",
            "batcave-architect",
            "batcave-system-design",
            "batcave-ai-workflow",
            "batcave-security-audit",
            "batcave-debugger",
            "batcave-testing-qa",
            "batcave-code-review",
            "batcave-launch-marketing",
            "batcave-doctor",
        ):
            self.assertTrue((self.vault / ".claude" / "skills" / skill / "SKILL.md").is_file())
            self.assertTrue((self.vault / ".agents" / "skills" / skill / "SKILL.md").is_file())

    def test_flush_and_fts5_recall(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)

        flush = run_cli(
            self.vault,
            "flush",
            "--kind",
            "decision",
            "--title",
            "Use SQLite FTS5 for Local Recall",
            "--body",
            "Chosen to avoid daemon RAM bloat on 16GB laptops while keeping BM25 recall instant.",
            "--tags",
            "sqlite,memory",
        )
        self.assertEqual(flush.returncode, 0, flush.stderr)
        saved = json.loads(flush.stdout)["saved"]
        self.assertTrue((self.vault / saved).is_file())

        recall = run_cli(self.vault, "recall", "SQLite BM25", "--json")
        self.assertEqual(recall.returncode, 0, recall.stderr)
        hits = json.loads(recall.stdout)
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0]["category"], "decisions")
        self.assertIn("SQLite", hits[0]["title"])

    def test_brief_respects_token_budget(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)
        for i in range(6):
            run_cli(
                self.vault,
                "flush",
                "--kind",
                "decision",
                "--title",
                f"Architecture Decision {i}",
                "--body",
                "Detailed engineering trade-off notes " * 12,
            )

        res = run_cli(self.vault, "brief", "--max-tokens", "220", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        payload = json.loads(res.stdout)
        self.assertLessEqual(payload["estimated_tokens"], 220)
        self.assertIn("# Batcave Session Brief", payload["brief"])

    def test_doctor_flags_bloated_notes(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)
        ok_doc = run_cli(self.vault, "doctor")
        self.assertEqual(ok_doc.returncode, 0, ok_doc.stderr)
        self.assertEqual(json.loads(ok_doc.stdout)["status"], "healthy")

        # Write a bloated note (>1,500 tokens)
        (self.vault / "atoms" / "huge.md").write_text("# Huge\n\n" + ("token " * 1600), encoding="utf-8")
        warn_doc = run_cli(self.vault, "doctor")
        report = json.loads(warn_doc.stdout)
        self.assertEqual(len(report["bloated_files"]), 1)
        self.assertTrue(report["warnings"])

    def test_audit_detects_gaps_and_scores_project(self) -> None:
        # Simulate a raw project missing .gitignore, tests, README, and having an exposed key
        (self.vault / "package.json").write_text('{"dependencies":{"next":"15.0.0","typescript":"5.0.0"}}', encoding="utf-8")
        fake_key = "sk-" + "1234567890abcdefghijklmnop"
        (self.vault / "app.ts").write_text(f'const apiKey = "{fake_key}";\n' + ("// line\n" * 600), encoding="utf-8")

        res = run_cli(self.vault, "audit", str(self.vault), "--json")
        self.assertEqual(res.returncode, 2)  # P0 critical findings present
        report = json.loads(res.stdout)
        self.assertIn("Next.js", report["stack"])
        self.assertGreaterEqual(report["summary"]["P0_kritik"], 2)
        self.assertGreaterEqual(report["summary"]["P1_onemli"], 3)
        self.assertLess(report["health_score"], 50)

    def test_graph_tracks_wikilinks_and_broken_links(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)
        (self.vault / "atoms" / "alpha.md").write_text("# Alpha\nLinks to [[beta]] and [[missing-note]] #mimari\n", encoding="utf-8")
        (self.vault / "atoms" / "beta.md").write_text("# Beta\nBack to [[alpha]] #mimari\n", encoding="utf-8")

        res = run_cli(self.vault, "graph")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["total_links"], 2)
        self.assertEqual(len(data["broken_links"]), 1)
        self.assertEqual(data["broken_links"][0]["target"], "missing-note")

    def test_plan_writes_action_plan_markdown(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)
        res = run_cli(self.vault, "plan", str(self.vault))
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["saved"], "projects/ACTION-PLAN.md")
        plan_text = (self.vault / "projects" / "ACTION-PLAN.md").read_text(encoding="utf-8")
        self.assertIn("# Batcave Eylem Planı", plan_text)

    def test_mcp_stdio_roundtrip(self) -> None:
        self.assertEqual(run_cli(self.vault, "init").returncode, 0)
        rpc_input = "\n".join(
            [
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
                json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "batcave_brief", "arguments": {"max_tokens": 300}}}),
            ]
        ) + "\n"
        proc = subprocess.run(
            [sys.executable, str(CLI), "--vault", str(self.vault), "mcp"],
            input=rpc_input,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        replies = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(replies), 3)
        self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "batcave")
        tool_names = [t["name"] for t in replies[1]["result"]["tools"]]
        self.assertIn("batcave_audit", tool_names)
        self.assertIn("batcave_graph", tool_names)
        self.assertFalse(replies[2]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
