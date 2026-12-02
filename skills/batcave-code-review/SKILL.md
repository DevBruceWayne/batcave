---
name: batcave-code-review
description: Commit ve PR öncesi kıdemli mühendis gözüyle kod inceleme: Tanrı dosyaları bölme, gereksiz bağımlılık temizliği, performans ve okunabilirlik kapısı.
---

# Batcave Code Review — Commit & PR Öncesi Kalite Kapısı

Her PR veya büyük commit öncesinde kodu şu 5 eksende denetle:

1. **Tek Sorumluluk & Modülerlik:** 500-550 satırı aşan "Tanrı dosyalar" (god files) var mı? Veri erişimi, iş mantığı ve UI katmanı ayrılmış mı?
2. **Bağımlılık Disiplini:** 10 satır standart kütüphane koduyla çözülecek iş için projeye 40 MB'lık npm/pip paketi eklenmiş mi?
3. **Sınır Koşulları & Hata Yönetimi:** Boş dizi, `null/None`, ağ zaman aşımı, Türkçe karakter (`çğıöşüİ`) ve eşzamanlı yazma durumları ele alınmış mı?
4. **Performans:** Döngü içinde gereksiz DB sorgusu (`N+1`), her tuş vuruşunda ağır yeniden çizim veya bellekte sınırsız büyüyen liste var mı?
5. **Temiz Diff:** İlgisiz dosya değişiklikleri, unutulmuş `console.log`/`print` debug satırları veya yorumlanmış ölü kodlar temizlendi mi?
