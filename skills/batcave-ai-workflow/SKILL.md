---
name: batcave-ai-workflow
description: Yapay zeka kodlama ajanlarını en verimli, en düşük token maliyeti ve 16 GB düşük donanımlı laptoplarda sıfır kasma ile çalıştırma protokolü.
---

# Batcave AI Workflow — Yapay Zeka Verimlilik & Maliyet Kalkanı

Yapay zekadan 10 kat verim almanın sırrı daha uzun prompt yazmak değil, **işi doğru katmanlara bölmektir.**

## 1. 4 Katmanlı Maliyet ve Kalite Mimarisi
1. **Katman 1 — Mimari & Zor Kararlar:** Üst seviye muhakeme modelini sadece planlama, kritik mimari karar ve zor hata ayıklama için kullan.
2. **Katman 2 — Tarama & Keşif:** Dosya okuma, log inceleme ve özetleme işlerini hafif/hızlı adımlarla çöz.
3. **Katman 3 — Deterministik Doğrulama (0 Token):** Sözdizimi, tip kontrolü, birim test ve linter (`node --check`, `tsc`, `pytest`, `unittest`, `bash -n`) daima yerelde çalıştırılır; modele "bu kod çalışır mı?" diye sorulmaz, kanıt üretilir.
4. **Katman 4 — Disk Tabanlı Hafıza:** Her turda 50K token geçmiş taşımak yerine kararları `batcave.py flush` ile Markdown'a yaz, yeni oturumda `batcave.py brief --max-tokens 450` ile başla.

## 2. Düşük Donanım (16 GB RAM Laptop) Odak Kuralları
- Aynı anda **tek ajan aracı**, **tek dev sunucusu**, **tek tarayıcı oturumu**.
- Paralel ağır build veya gereksiz arka plan daemon çalıştırma.
- Tam test takımı CI'da koşar; yerelde sadece değişen dosyanın testi çalıştırılır.

## 3. Altın Geliştirme Döngüsü
1. `recall` ile geçmiş kararları kontrol et.
2. Küçük ve atomik bir değişiklik yap.
3. Yerel test / sözdizimi / tarayıcı doğrulaması çalıştır.
4. Temiz tek amaçlı commit at ve kalıcı öğrenimi `flush` ile kaydet.
