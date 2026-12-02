"""Sıfır-token deterministik proje denetim motoru (`batcave.py audit`).

Herhangi bir projenin kök dizinini tarayarak stack'i algılar; güvenlik (P0),
mimari/test/CI (P1) ve ajan/pazarlama (P2) eksikliklerini somut çözüm önerisi
ve ilgili Batcave becerisiyle (skill) birlikte raporlar.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".next",
    "dist",
    "build",
    "out",
    ".venv",
    "venv",
    "__pycache__",
    ".batcave",
    ".batcave-engine",
    ".turbo",
    ".cache",
}

CODE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".swift", ".java", ".kt", ".rb", ".php"}

SECRET_PATTERNS = (
    ("OpenAI / Anthropic API Key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|github_pat)_[A-Za-z0-9_]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
)


def _detect_stack(root: Path) -> list[str]:
    stack: list[str] = []
    pkg_json = root / "package.json"
    if pkg_json.is_file():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            if "next" in deps:
                stack.append("Next.js")
            elif "expo" in deps or "react-native" in deps:
                stack.append("React Native / Expo")
            elif "react" in deps:
                stack.append("React")
            elif "vue" in deps:
                stack.append("Vue")
            else:
                stack.append("Node.js")
            if "typescript" in deps:
                stack.append("TypeScript")
        except json.JSONDecodeError:
            stack.append("Node.js (bozuk package.json)")

    if (root / "pyproject.toml").is_file() or (root / "requirements.txt").is_file() or list(root.glob("*.py")):
        stack.append("Python")
    if (root / "go.mod").is_file():
        stack.append("Go")
    if (root / "Cargo.toml").is_file():
        stack.append("Rust")
    if (root / "index.html").is_file() and not pkg_json.is_file():
        stack.append("Vanilla Web (HTML/CSS/JS)")
    return stack or ["Bilinmeyen / Genel Proje"]


def _walk_files(root: Path, max_files: int = 1500) -> list[Path]:
    found: list[Path] = []
    stack = [root]
    while stack and len(found) < max_files:
        curr = stack.pop()
        try:
            entries = sorted(curr.iterdir(), key=lambda p: p.name)
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name in IGNORE_DIRS:
                    continue
                stack.append(entry)
            elif entry.is_file():
                found.append(entry)
                if len(found) >= max_files:
                    break
    return found


def run_project_audit(project_dir: Path) -> dict[str, object]:
    """Proje kök dizinini tarar ve P0/P1/P2 eksiklik raporunu döndürür."""
    root = project_dir.resolve()
    stack = _detect_stack(root)
    files = _walk_files(root)

    findings: list[dict[str, str]] = []

    def add(severity: str, area: str, title: str, fix: str, skill: str) -> None:
        findings.append(
            {
                "severity": severity,
                "area": area,
                "title": title,
                "fix": fix,
                "skill": skill,
            }
        )

    # 1. Güvenlik: .env ve .gitignore kontrolü
    gitignore = root / ".gitignore"
    gi_text = gitignore.read_text(encoding="utf-8", errors="replace") if gitignore.is_file() else ""
    if not gitignore.is_file():
        add(
            "P0",
            "güvenlik",
            ".gitignore dosyası yok",
            "Proje köküne .gitignore ekle; .env, node_modules, __pycache__ ve build çıktılarını hariç tut.",
            "batcave-security-audit",
        )
    elif ".env" not in gi_text and (root / ".env").is_file():
        add(
            "P0",
            "güvenlik",
            ".env dosyası var ama .gitignore içinde hariç tutulmamış",
            ".gitignore içine hemen `.env` ve `.env.*` satırlarını ekle; sırların repoya sızmasını engelle.",
            "batcave-security-audit",
        )

    # 2. Güvenlik: Kaynak kodda hardcoded sır taraması + Tanrı dosya taraması
    secret_hits: list[str] = []
    god_files: list[str] = []
    has_tests = False

    for f in files:
        rel = f.relative_to(root).as_posix()
        lower = rel.lower()
        if (
            "test" in lower
            or "spec" in lower
            or f.parent.name in ("tests", "__tests__", "spec")
        ) and f.suffix in CODE_EXTS:
            has_tests = True

        if f.suffix not in CODE_EXTS:
            continue

        try:
            if f.stat().st_size > 512_000:
                continue
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        line_count = text.count("\n") + 1
        if line_count > 550:
            god_files.append(f"{rel} ({line_count} satır)")

        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                secret_hits.append(f"{rel} ({label})")
                break

    if secret_hits:
        add(
            "P0",
            "güvenlik",
            f"Kaynak kodda açık API anahtarı / token şüphesi ({len(secret_hits)} dosya)",
            f"Şu dosyalardaki gizli anahtarları .env ortam değişkenine taşı ve anahtarları yenile: {', '.join(secret_hits[:5])}",
            "batcave-security-audit",
        )

    if god_files:
        add(
            "P1",
            "mimari",
            f"550 satırı aşan büyük (Tanrı) dosyalar tespit edildi ({len(god_files)} dosya)",
            f"Bakım ve AI bağlam verimliliği için modüllere böl: {', '.join(god_files[:5])}",
            "batcave-code-review",
        )

    # 3. Test & CI kontrolü
    if not has_tests:
        add(
            "P1",
            "test",
            "Projede otomatik test dosyası bulunamadı",
            "Kritik iş mantığı için hızlı yerel birim testleri (unittest / vitest / pytest) ekle.",
            "batcave-testing-qa",
        )

    workflows_dir = root / ".github" / "workflows"
    if not workflows_dir.is_dir() or not list(workflows_dir.glob("*.y*ml")):
        add(
            "P2",
            "ci-cd",
            "GitHub Actions CI akışı bulunamadı",
            ".github/workflows/ci.yml ekleyip her push ve PR'da otomatik lint + test çalıştır.",
            "batcave-system-design",
        )

    # 4. Yapay Zeka Ajan & Hafıza Hazırlığı
    if not (root / "CLAUDE.md").is_file() and not (root / "AGENTS.md").is_file():
        add(
            "P1",
            "ai-hazirlik",
            "Ajan kural dosyası (AGENTS.md / CLAUDE.md) eksik",
            "`python3 batcave.py --vault . init` çalıştırarak 4 katmanlı maliyet kalkanı ve kalıcı hafızayı kur.",
            "batcave-ai-workflow",
        )

    if not (root / "BRAIN.md").is_file():
        add(
            "P2",
            "hafiza",
            "Kalıcı ikinci beyin (BRAIN.md) kurulmamış",
            "Oturumlar arası unutkanlığı bitirmek için `python3 batcave.py --vault . init` çalıştır.",
            "batcave-flush",
        )

    # 5. Dokümantasyon & Pazarlama Hazırlığı
    readme = root / "README.md"
    if not readme.is_file():
        add(
            "P1",
            "pazarlama",
            "README.md dosyası eksik",
            "Tek cümlelik değer önerisi, kurulum komutu ve canlı demo/ekran görüntüsü içeren net bir README.md ekle.",
            "batcave-launch-marketing",
        )
    else:
        rm_text = readme.read_text(encoding="utf-8", errors="replace")
        if len(rm_text.strip()) < 250:
            add(
                "P2",
                "pazarlama",
                "README.md çok kısa (ürün vitrini zayıf)",
                "Neyi çözdüğünü, mimarisini, kurulum adımlarını ve ekran görüntüsü/demo bağlantısını ekle.",
                "batcave-launch-marketing",
            )

    if not (root / "LICENSE").is_file():
        add(
            "P2",
            "acik-kaynak",
            "LICENSE dosyası yok",
            "Açık kaynak paylaşım planlıyorsan MIT veya Apache-2.0 LICENSE dosyası ekle.",
            "batcave-launch-marketing",
        )

    # Sağlık puanı hesapla (100 üzerinden)
    penalties = {"P0": 25, "P1": 12, "P2": 5}
    score = max(0, 100 - sum(penalties.get(item["severity"], 5) for item in findings))

    return {
        "project": str(root),
        "stack": stack,
        "files_scanned": len(files),
        "health_score": score,
        "summary": {
            "P0_kritik": sum(1 for f in findings if f["severity"] == "P0"),
            "P1_onemli": sum(1 for f in findings if f["severity"] == "P1"),
            "P2_iyilestirme": sum(1 for f in findings if f["severity"] == "P2"),
        },
        "findings": findings,
    }
