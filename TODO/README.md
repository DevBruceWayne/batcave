# Batcave TODO & Yol Haritası Sistemi

Bu klasör, **`DevBruceWayne/batcave`** reposunun dağınık notlara boğulmadan, net öncelikler ve ölçülebilir bitiş kriterleriyle (**Definition of Done**) yönetilmesi için tek merkezdir.

---

## Nasıl Çalışır? (3 Basit Kural)

1. **Tek Sürüm Odak Kuralı:** Bir dosya (`01-v1.4-...`) tamamlanmadan sıradaki sürüme (`02-v1.5-...`) geçilmez.
2. **Öncelik Etiketleri:**
   - **`[P0]` Kritik:** Sürüm çıkışı için zorunlu.
   - **`[P1]` Önemli:** Kullanıcı deneyimini ve yıldız/kullanım hızını doğrudan artıran işler.
   - **`[P2]` İyileştirme:** Vakit kalırsa veya topluluk PR'ı ile alınacak ekler.
3. **Bitiş Kriteri (Definition of Done):** Bir madde `[x]` işaretlenmeden önce:
   - Kod değişikliği varsa `python3 -m unittest discover -s tests -v` **%100 geçmeli**.
   - İlgili `.md` / `README.md` dokümantasyonu güncellenmeli.
   - Küçük, tek amaçlı commit ile `main` dalına pushlanmalı.

---

## Aktif Dosya Haritası

| Sıra | Dosya | Odak | Durum |
|---|---|---|---|
| **1** | [01-v1.4-dagitim-ve-md.md](01-v1.4-dagitim-ve-md.md) | `npx` çalıştırıcı, `.md` vitrin cilası, MCP 5 satırlık kurulum rehberi | Sıradaki Hedef |
| **2** | [02-v1.5-core-ve-mcp.md](02-v1.5-core-ve-mcp.md) | Gelişmiş `audit` kuralları, oturum maliyet telemetrisi, otomatik git hook | Planlandı |
| **3** | [03-v2.0-ekosistem.md](03-v2.0-ekosistem.md) | `blueprint` proje iskeleti sihirbazı, terminal TUI, topluluk skill yapısı | Vizyon |
| **4** | [04-pazarlama-ve-buyume.md](04-pazarlama-ve-buyume.md) | 20 sn terminal demo, GitHub Release, X + YouTube organik dağıtım | Sürekli |

---

## Tamamlanan Sürümler (Arşiv)
- [x] **v1.0.0:** Çekirdek Obsidian + SQLite FTS5 motoru (`storage`, `index`, `brief`, `doctor`, `adapters`) + `INSTALL.md` + 4/4 test.
- [x] **v1.1.0:** Tam Türkçe vitrin (`README.md`, `INSTALL.md`), 7 Türkçe skill ve 3 mühendislik rehberi (`guides/`).
- [x] **v1.2.0:** Sıfır-token proje röntgen motoru (`batcave.py audit`), 12 ücretsiz Türkçe skill, GitHub Actions CI + 5/5 test.
- [x] **v1.3.0:** Sıfır bağımlılık stdio **MCP sunucusu** (`batcave.py mcp`), `[[wikilink]]` bilgi grafı (`graph`), otomatik `ACTION-PLAN.md` (`plan`), canlı Git bağlamı + 8/8 test.
