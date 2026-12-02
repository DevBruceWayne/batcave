"""Denetim bulgularını doğrudan uygulanabilir `projects/ACTION-PLAN.md` kontrol listesine dönüştürür."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .audit import run_project_audit
from .storage import atomic_write


def generate_action_plan(project_dir: Path, write_file: bool = True) -> dict[str, object]:
    """Projeyi denetler ve önceliklendirilmiş Markdown eylem planı üretir."""
    root = project_dir.resolve()
    report = run_project_audit(root)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        f"# Batcave Eylem Planı — {root.name}",
        "",
        f"- **Tarih:** {now}",
        f"- **Algılanan Stack:** {', '.join(report['stack'])}",
        f"- **Sağlık Puanı:** `{report['health_score']}/100`",
        "",
    ]

    findings = report["findings"]
    if not findings:
        lines.append("Tüm temel güvenlik, mimari, test ve ajan kontrolleri temiz.")
    else:
        for sev, header in (
            ("P0", "## P0 — Kritik (Hemen Çöz)"),
            ("P1", "## P1 — Önemli (Bu Sprint)"),
            ("P2", "## P2 — İyileştirme & Lansman"),
        ):
            group = [f for f in findings if f["severity"] == sev]
            if not group:
                continue
            lines.append(header)
            for item in group:
                lines.append(f"- [ ] **[{item['area'].upper()}] {item['title']}**")
                lines.append(f"  - Çözüm: {item['fix']}")
                lines.append(f"  - Skill: `{item['skill']}`")
            lines.append("")

    markdown = "\n".join(lines).rstrip() + "\n"
    saved_rel = None
    if write_file:
        out_path = root / "projects" / "ACTION-PLAN.md"
        atomic_write(out_path, markdown)
        saved_rel = out_path.relative_to(root).as_posix()

    return {
        "ok": True,
        "health_score": report["health_score"],
        "findings_count": len(findings),
        "saved": saved_rel,
        "markdown": markdown,
    }
