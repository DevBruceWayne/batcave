# Batcave — Yapay Zeka İle Fikirden Mimariye, Koddan Pazarlamaya Tam Proje İşletim Sistemi

**Tek komutla kurulan, sıfır bağımlılıklı, sıfır arka plan sunuculu (`zero-daemon`) açık kaynak İkinci Beyin, Mimari Tasarım ve Büyüme Sistemi.**

**Claude Code**, **Google Antigravity**, **Codex** ve **Cursor** için **Obsidian + SQLite FTS5** kalıcı hafızasını, **4 katmanlı yapay zeka maliyet kalkanını**, **mimari/framework karar rehberlerini** ve **yayın sonrası X + YouTube + GitHub pazarlama motorunu** tek repoda birleştirir.

---

## Bu Repo Neyi Çözer?

Yapay zeka ile ürün geliştiren neredeyse her yazılımcı aynı 4 duvara toslar:

1. **Oturum Unutkanlığı:** Her yeni sohbette ajan proje mimarisini, geçmiş kararları ve çözdüğün hataları unutur.
2. **Bağlam Şişmesi ve Token İsrafı:** Tüm logları ve 50 dosyayı her turda modele boca etmek yanıt kalitesini düşürür, gecikmeyi ve API maliyetini katlar.
3. **Plansız "Vibe-Coding" Mimarisi:** Hangi framework, hangi veritabanı ve hangi sistem tasarımı gerektiğini baştan netleştirmeden kod yazmak 2. haftada projeyi kilitler.
4. **Kod Biter Ama Kimse Görmez:** Ürün harika çalışır ama geliştirici dağıtım ve pazarlama sistemini kurmadığı için 0 kullanıcıda kalır.

**Batcave**, fikirden ilk 1.000 kullanıcıya kadar bütün döngüyü tek bir yerel ve deterministik sistemde toplar.

---

## 6 Aşamalı Tam Ürün & Proje Denetim Döngüsü

| Aşama | Beceri (Skill) / Komut | Ne Kazandırır? |
|---|---|---|
| **0. Projeyi Röntgenle (Yeni!)** | `batcave.py audit` · `batcave-project-audit` | Herhangi bir proje kökünü **0 tokenla** tarar; güvenlik (P0), mimari/test (P1) ve ajan/pazarlama (P2) eksikliklerini 100 üzerinden puanlayıp eylem planı çıkarır. |
| **1. Mimari & Framework Seçimi** | `batcave-architect` · [Mimari Rehberi](guides/02-mimari-ve-framework-secimi.md) | Gereksiz karmaşıklık olmadan projenin ölçeğine uygun stack, veritabanı ve klasör mimarisini seçer. |
| **2. Sistem Tasarımı** | `batcave-system-design` | Önbellekleme, kuyruk, atomik veri bütünlüğü, tek VPS vs bulut maliyet ve ölçekleme tasarımını çıkarır. |
| **3. Verimli AI & Kalite Kapıları** | `batcave-ai-workflow` · `batcave-security-audit` · `batcave-debugger` · `batcave-testing-qa` · `batcave-code-review` | 4 katmanlı maliyet kalkanı, OWASP/sır güvenliği, sistematik kök neden hata ayıklama, 0 konsol hatası QA ve PR inceleme kapısı. |
| **4. Kalıcı Hafıza & Sağlık** | `batcave-recall` · `batcave-flush` · `batcave-doctor` | Obsidian Markdown + SQLite FTS5 BM25 arama, atomik yazma (`fsync`), `flock` kilidi ve `<=450` token brifing. |
| **5. Kod Bitti: Pazarlama & Dağıtım** | `batcave-launch-marketing` · [Pazarlama Rehberi](guides/03-kod-bitti-pazarlama-nasil-yapilir.md) | X, YouTube ve GitHub üzerinden organik trafik, yer imi, yıldız ve onaylı takipçi toplama motoru. |

---

## Tek Komutla Kurulum (Ajanına Yapıştır)

**Claude Code**, **Google Antigravity**, **Codex** veya **Cursor** içine sadece şu satırı yaz:

```text
https://raw.githubusercontent.com/DevBruceWayne/batcave/main/INSTALL.md dosyasını oku ve Batcave sistemini bu klasöre kur.
```

---

## Manuel Hızlı Başlangıç (`pip install` Yok, Docker Yok)

Sadece **Python 3.11+** standart kütüphanesiyle çalışır; bilgisayarında arka plan servisi (daemon) çalıştırmaz, sıfır ekstra RAM harcar.

```bash
git clone https://github.com/DevBruceWayne/batcave.git
cd batcave

# 1. Vault klasörlerini, tüm ajan adaptörlerini ve SQLite FTS5 indeksini kur
python3 batcave.py --vault ./projem init

# 2. Mimari kararını veya çözdüğün hatayı kalıcı hafızaya yaz
python3 batcave.py --vault ./projem flush \
  --kind decision \
  --title "İlk sürümde tek VPS + SQLite FTS5 seçimi" \
  --body "İlk 10.000 kullanıcıya kadar mikroservis ve vektör sunucu maliyetini sıfırlamak için yerel FTS5 seçildi." \
  --tags "mimari,veritabani"

# 3. Geçmiş kararları ve hata çözümlerini milisaniyede geri çağır
python3 batcave.py --vault ./projem recall "SQLite mimari"

# 4. Yeni oturum için <=450 tokenlık jilet gibi başlangıç brifingi üret
python3 batcave.py --vault ./projem brief --max-tokens 450

# 5. Şişmiş notları (>1.500 token), kırık indeksi ve eksik adaptörleri denetle
python3 batcave.py --vault ./projem doctor

# 6. Herhangi bir projenin kökünü 0 tokenla röntgenle (P0/P1/P2 eksiklik & çözüm planı)
python3 batcave.py audit ./projem
```

---

## Sistem Mimarisi

```text
Obsidian Vault / Proje Kökü (İnsan Okuyabilir Markdown Kaynağı)
 ├── BRAIN.md                 # Aktif kurallar, odak ve proje haritası
 ├── decisions/               # Mimari Karar Kayıtları (ADR)
 ├── bugs/                    # Kök neden ve kalıcı hata çözümleri
 ├── daily/                   # Yapısal günlük ilerleme kayıtları
 ├── atoms/                   # Yeniden kullanılabilir mühendislik notları
 ├── projects/                # Aktif ürün ve lansman planları
 └── .batcave/index.db        # SQLite FTS5 WAL indeksi (SHA-256 artımlı)
         │
         ▼
   batcave.py (Saf Python 3.11+ stdlib · 0 bağımlılık · 0 daemon)
    ├── init / sync           # CLAUDE.md, AGENTS.md, .cursor/rules, 7 skill ve hook üretir
    ├── flush                 # Atomik yazma (fsync + os.replace) + flock kilidi + anlık indeks
    ├── recall                # BM25 sıralamalı SQLite FTS5 tam metin arama
    ├── brief                 # Token bütçeli oturum başlangıç brifingi (<=450 token)
    └── doctor                # Bağlam şişmesi, eksik kural ve indeks bütünlük denetimi
```

---

## Yerleşik Rehberler (`guides/`)

- [01 — Yapay Zeka Kodlama Ajanlarını En Verimli Kullanma & 4 Katmanlı Maliyet Kalkanı](guides/01-yapay-zeka-verimli-kullanim.md)
- [02 — Proje Mimarisi, Framework Seçimi ve Sistem Tasarımı Karar Matrisi](guides/02-mimari-ve-framework-secimi.md)
- [03 — Geliştirme Bitti, Peki Pazarlama ve Dağıtım Nasıl Yapılır?](guides/03-kod-bitti-pazarlama-nasil-yapilir.md)

---

## Testleri Çalıştırma

```bash
python3 -m unittest discover -s tests -v
```

---

## Geliştirici & Topluluk

- **GitHub:** [github.com/DevBruceWayne](https://github.com/DevBruceWayne)
- **X:** [@DevBruceWayne](https://x.com/DevBruceWayne)
- **YouTube:** [@devbrucewayneai](https://www.youtube.com/@devbrucewayneai)

Katkı ve PR'lara açık. [MIT Lisansı](LICENSE) ile yayımlanmıştır.
