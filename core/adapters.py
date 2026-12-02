"""Claude Code, Google Antigravity, Codex ve Cursor için ince istemci adaptör üreteci."""

from __future__ import annotations

import shutil
from pathlib import Path

from .storage import atomic_write

SHARED_RULES = """# Batcave Ajan Hafıza, Mimari ve Maliyet Protokolü

Bu çalışma alanı **Batcave** yerel İkinci Beyin ve Proje İşletim Sistemini kullanır (sıfır bağımlılık, sıfır daemon).

## Zorunlu Oturum Döngüsü
1. **Oturum Başlangıcı:** Ham geçmişi okumak yerine `python3 batcave.py brief --max-tokens 450` çalıştır.
2. **Tahmin Etme, Hatırla:** Geçmiş karar, mimari veya hata çözümü için `python3 batcave.py recall "<konu>"` kullan.
3. **4 Katmanlı Maliyet ve Verimlilik Kalkanı:**
   - **Katman 1 (Karar & Mimari):** Zor mimari ve ürün kararlarını üst seviye modele ayır.
   - **Katman 2 (Tarama & İnceleme):** Dosya tarama, log okuma ve diff özetleme işlerini hafif/hızlı adımlarda tut.
   - **Katman 3 (Deterministik Doğrulama — 0 Token):** Test, linter, sözdizimi ve tip kontrollerini yerel araçlarla yap.
   - **Katman 4 (Disk Hafızası):** Kalıcı kararları sohbet geçmişine değil `decisions/`, `bugs/` ve `daily/` altına yaz.
4. **Oturum Sonu:** Kalıcı karar veya çözülen hatayı `python3 batcave.py flush --kind decision|bug|daily --title "..." --body "..."` ile kaydet.

## Yerleşik 12 Ücretsiz Beceri (Skills)
- `batcave-project-audit`: `batcave.py audit` ile projeyi 0 tokenla röntgenleyip P0/P1/P2 eylem planı çıkarır
- `batcave-architect`: Proje mimarisi, framework ve veritabanı karar matrisi
- `batcave-system-design`: Sistem tasarımı, ölçekleme, önbellekleme ve maliyet optimizasyonu
- `batcave-ai-workflow`: Yapay zeka ajanlarını yüksek verimle ve düşük RAM/tokenla çalıştırma
- `batcave-security-audit`: Sır sızıntısı (.env/API key), OWASP, yetkilendirme ve enjeksiyon denetimi
- `batcave-debugger`: Sistematik kök neden analizi ve kalıcı hata kaydı
- `batcave-testing-qa`: Değişen dosya testi, sözdizimi kapısı ve 0 konsol hatası canlı QA
- `batcave-code-review`: Tanrı dosya, bağımlılık temizliği, performans ve PR kalite kapısı
- `batcave-launch-marketing`: Kod bittikten sonra X + YouTube + GitHub organik büyüme ve dağıtım
- `batcave-recall` / `batcave-flush` / `batcave-doctor`: Hafıza arama, kayıt ve sağlık denetimi
"""


def sync_adapters(vault_dir: Path, source_root: Path) -> list[str]:
    """Başlıca ajan istemcileri için kural dosyalarını, skill ve hook'ları senkronize eder."""
    written: list[str] = []

    targets = (
        vault_dir / "CLAUDE.md",
        vault_dir / "AGENTS.md",
        vault_dir / ".cursor" / "rules" / "batcave.mdc",
    )
    for target in targets:
        atomic_write(target, SHARED_RULES)
        written.append(target.relative_to(vault_dir).as_posix())

    # Yerleşik skill'leri .claude/skills ve .agents/skills altına kopyala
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

    # Çalıştırılabilir yaşam döngüsü hook'larını .claude/hooks altına kopyala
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
