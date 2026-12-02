---
name: batcave-testing-qa
description: Düşük maliyetli, yüksek güvenli test ve canlı QA protokolü: değişen dosya testi, sözdizimi/tip kapısı ve 0 konsol hatası doğrulaması.
---

# Batcave Testing & QA — Hızlı ve Güvenilir Doğrulama

Test yazmak vakit kaybı değil, yapay zeka ajanının kendi kodunu **0 tokenla doğrulaması** için en ucuz sigortadır.

## 1. Yerel vs CI Test Disiplini
- **Yerelde (Hızlı):** Sadece değiştirdiğin dosyanın sözdizimi (`node --check`, `python3 -m py_compile`, `bash -n`) ve ilgili birim testini çalıştır.
- **CI'da (Tam Takım):** Tüm birim, entegrasyon ve E2E testlerini GitHub Actions üzerinde koştur.

## 2. UI / Web Uygulamaları İçin Canlı Görsel QA
Bir arayüz değişikliğinden sonra "çalışıyordur" deme:
1. Sayfayı yerel sunucuda aç.
2. Tarayıcı konsolunda **`0` konsol hatası** ve **`0` başarısız ağ isteği (`>=400`)** olduğunu doğrula.
3. En az 1 gerçek kullanıcı akışını (arama, filtreleme, form gönderimi, koyu/açık tema, mobil görünüm) uçtan uca test et.
4. Taşma (overflow), üst üste binen popup/araç çubuğu veya kırık link varsa commit öncesi düzelt.
