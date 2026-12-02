# 02 — Proje Mimarisi, Framework Seçimi ve Sistem Tasarımı Karar Matrisi

Yeni bir projede en pahalı hata kötü kod yazmak değil, **ilk günden 100 kişilik ekip mimarisi kurup 3 haftada kilitlenmektir.**

---

## 1. Hangi Projede Hangi Framework?

| Proje Tipi | En Verimli Stack | Ne Zaman Seçilir? |
|---|---|---|
| **Hızlı İnteraktif Araç / Harita / Simülasyon** | Saf HTML + CSS + Vanilla JS | Sıfır bağımlılık, 50 ms açılış, GitHub Pages ile 0 TL yayın. |
| **Web SaaS & İçerik Platformu** | Next.js (App Router) + TypeScript + Postgres | SEO + auth + API + UI tek repoda, hızlı iterasyon. |
| **Veri / AI / Otomasyon Backend'i** | Python FastAPI (veya Node Hono) + Pydantic/Zod | Temiz şema doğrulama, hızlı LLM/veri kütüphanesi desteği. |
| **Mobil Uygulama (iOS + Android)** | React Native + Expo | Tek kod tabanı, hızlı mağaza çıkışı. |
| **Yerel CLI & Ajan Motoru** | Saf Python 3.11+ (stdlib + SQLite FTS5) veya Go | Sıfır `pip/npm` kırılması, tek komutla her makinede çalışma. |

---

## 2. Veritabanı & Sunucu Seçimi (Maliyet Dostu Ölçek)

- **0 - 10.000 Kullanıcı:**
  - Tek VPS (`Coolify` veya `Caddy`) + tek **PostgreSQL** (veya yerel araçlarda **SQLite WAL + FTS5**).
  - Mikroservis yok, Kubernetes yok. Modüler monolit ile başla.
- **10.000 - 100.000 Kullanıcı:**
  - Statik varlıkları Cloudflare CDN arkasına al.
  - Uzun işleri (video render, toplu mail, scraping) kuyruğa taşı (`BullMQ`, `NATS` veya `Trigger.dev`).
  - Sadece gerçek yavaşlayan sorgulara indeks ve kısa süreli önbellek (`Redis`/`Dragonfly`) ekle.

---

## 3. Kod Yazmadan Önce 5 Maddelik Mimari Kontrol Listesi
1. Veri şeması ve tek doğruluk kaynağı (`Source of Truth`) belli mi?
2. Dış API (LLM, ödeme, e-posta) kesilirse sistem nasıl davranıyor?
3. Maliyet sınırı (rate limit + günlük bütçe tavanı) tanımlı mı?
4. Gizli anahtarlar `.env` içinde ve `.gitignore` ile korunuyor mu?
5. Bu karar `batcave.py flush --kind decision` ile `decisions/` altına kaydedildi mi?
