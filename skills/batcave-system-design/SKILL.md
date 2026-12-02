---
name: batcave-system-design
description: Bir ürünün sistem tasarımını, veri akışını, önbellekleme, kuyruk, hata toleransı ve düşük maliyetli sunucu mimarisini çıkarır.
---

# Batcave System Design — Pratik Sistem Tasarımı Becerisi

Teorik diyagramlar değil, gerçek bütçede ayakta kalan ve bakımı kolay sistemler tasarla.

## 1. Ölçek Kademeleri (Erken Optimizasyon Yapma)
- **0 - 10.000 Kullanıcı:** Tek güçlü VPS (`Coolify` veya `Caddy` + `Docker Compose`), tek **Postgres** veya **SQLite (WAL)**, bellek içi önbellek veya tek Redis/Dragonfly. Mikroservis yok!
- **10.000 - 100.000 Kullanıcı:** Okuma/yazma ayrımı, CDN (Cloudflare), arka plan iş kuyruğu (BullMQ / NATS / Trigger.dev), katmanlı indeksleme ve hız sınırlama (rate limiting).
- **100.000+ Kullanıcı:** Darboğaz ölçümü (profiling) sonrası sadece gerçek yük binen modülü ayır.

## 2. Her Sistem Tasarımında Olması Gereken 5 Kontrol
1. **Tek Doğruluk Kaynağı (Source of Truth):** Veri nerede yaşıyor, çakışma nasıl önleniyor? (Atomik yazma, idempotency key, DB unique constraint)
2. **Hata ve Geri Çekme (Retry & Fallback):** Dış API (LLM, ödeme, e-posta) çökerse uygulama kilitleniyor mu yoksa güvenli kuyruğa mı alıyor?
3. **Maliyet Tavanı:** Sonsuz döngüye giren bir webhook veya ajan bütçeyi patlatabilir mi? (Hard rate limit + günlük bütçe sınırı koy.)
4. **Gözlemlenebilirlik:** Yapısal JSON log, temel gecikme (p95) ve hata alarmı var mı?
5. **Güvenlik Temeli:** `.env` sırları repoya girmez, kullanıcı girdisi sınırlanır, yetkilendirme sunucu tarafında doğrulanır.

## 3. Kayıt
Onaylanan sistem tasarımını `projects/` veya `decisions/` altına `batcave.py flush` ile işle.
