# 01 — Yapay Zeka Kodlama Ajanlarını En Verimli Kullanma Rehberi

Çoğu geliştirici yapay zekayı tek bir dev sohbet penceresi gibi kullanır. 20. mesajda bağlam şişer, model kuralları unutmaya başlar, maliyet fırlar ve kod kalitesi düşer.

Bu rehber, gerçek projelerde test edilmiş **4 Katmanlı Verimlilik & Maliyet Kalkanını** özetler.

---

## 1. 4 Katmanlı Model & İş Yönlendirme Mimarisi

Her işi en pahalı modele vermek yerine işi 4 net katmana böl:

| Katman | Görev | Araç / Maliyet |
|---|---|---|
| **Katman 1: Karar & Mimari** | Proje mimarisi, veri modeli, zor hata analizi, güvenlik sınırları | Üst seviye muhakeme modeli (görev başına 1 kez net plan) |
| **Katman 2: Tarama & Keşif** | Dosya okuma, diff özetleme, log tarama, doküman inceleme | Hızlı ve hafif model |
| **Katman 3: Deterministik Doğrulama** | Sözdizimi, tip kontrolü, birim test, linter, canlı tarayıcı QA | **Yerel araçlar (`0` token)** |
| **Katman 4: Kalıcı Disk Hafızası** | Mimari kararlar (`decisions/`), hata kök nedenleri (`bugs/`), günlük akış | **Obsidian Markdown + SQLite FTS5 (`batcave.py`)** |

> Kural: Modele "bu kod çalışıyor mu?" diye sorma. Yerelde test/lint/tarayıcı çalıştır, gerçek çıktıyı doğrula.

---

## 2. Bağlam Hijyeni (Context Hygiene)

- **Tek görev = Tek temiz oturum:** Bir özelliği bitirince kararları `batcave.py flush` ile diske yaz, yeni özelliğe `batcave.py brief --max-tokens 450` ile tertemiz başla.
- **Tüm klasörü okutma:** Önce `batcave.py recall "<anahtar kelime>"` ile sadece ilgili 1-3 kartı çek.
- **Şişmiş notu böl:** `batcave.py doctor` 1.500 tokenı geçen notları yakalar; büyük belgeleri küçük atomik kartlara ayır.

---

## 3. 16 GB RAM Laptop (Düşük Donanım) Odak Disiplini

- Aynı anda **tek ajan aracı**, **tek geliştirme sunucusu**, **tek tarayıcı/simülatör**.
- Paralel ağır build ve gereksiz arka plan servisi (`daemon`) çalıştırma.
- Tüm test takımını CI'da koştur; yerelde yalnızca değiştirdiğin modülün testini çalıştır.
