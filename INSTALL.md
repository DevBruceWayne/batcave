# Batcave — Tek Komutla Kurulum Dosyası (`INSTALL.md`)

> Bu dosyanın bağlantısını **Claude Code**, **Google Antigravity**, **Codex** veya **Cursor** içine yapıştır:
>
> `"https://raw.githubusercontent.com/DevBruceWayne/batcave/main/INSTALL.md dosyasını oku ve Batcave sistemini bu klasöre kur."`

## Yapay Zeka Ajanı İçin Kurulum Adımları

Hedef proje veya Obsidian klasörünün içinde sırasıyla şu adımları uygula:

1. Python 3.11+ kurulu olduğunu doğrula:
   ```bash
   python3 --version
   ```
2. `DevBruceWayne/batcave` motorunu `.batcave-engine` klasörüne çek:
   ```bash
   git clone --depth 1 https://github.com/DevBruceWayne/batcave.git .batcave-engine
   ```
3. Vault klasörlerini, SQLite FTS5 indeksini ve tüm ajan adaptörlerini (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/batcave.mdc`, `.claude/skills/`, `.agents/skills/`, `.claude/hooks/`) başlat:
   ```bash
   python3 .batcave-engine/batcave.py --vault . init
   ```
4. Sağlık kontrolünü çalıştır (`status: healthy` dönmeli):
   ```bash
   python3 .batcave-engine/batcave.py --vault . doctor
   ```
5. Mevcut projenin eksikliklerini 0 tokenla tara ve öncelikli eylem planını çıkar:
   ```bash
   python3 .batcave-engine/batcave.py audit .
   ```
6. İlk kompakt oturum brifingini üret:
   ```bash
   python3 .batcave-engine/batcave.py --vault . brief --max-tokens 450
   ```
7. Kullanıcıya kurulumun tamamlandığını, `audit` raporunda çıkan P0/P1/P2 eksikliklerini, aktif olan 12 beceriyi (`skills/`) ve `guides/` rehberlerini özetle.
