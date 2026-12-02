---
name: batcave-project-audit
description: Herhangi bir projenin kök dizinini `batcave.py audit` ile tarayıp güvenlik (P0), mimari/test (P1) ve ajan/pazarlama (P2) eksikliklerini tespit eder ve adım adım iyileştirme planı çıkarır.
---

# Batcave Project Audit — Projeyi Röntgenleme ve İyileştirme Planı

Batcave bir projenin köküne konduğunda ilk çalıştırılacak beceridir. Projeyi sıfır tokenla tarar ve *"projede şu eksiklikler var, şu sırayla düzenlemeliyiz"* planını üretir.

## 1. Deterministik Taramayı Çalıştır (0 Token)
```bash
python3 batcave.py audit .
```
*(JSON çıktı için: `python3 batcave.py audit . --json`)*

## 2. Bulguları Öncelik Sırasına Göre Çöz
- **P0 (Kritik — Hemen Düzelt):** `.gitignore` eksikliği, repoya sızmış `.env`, kaynak kodda açık API anahtarı (`batcave-security-audit`).
- **P1 (Önemli — Bu Sprintte Düzelt):** 550 satırı geçen Tanrı dosyalar (`batcave-code-review`), eksik testler (`batcave-testing-qa`), eksik `AGENTS.md`/`CLAUDE.md` (`batcave-ai-workflow`), eksik `README.md`.
- **P2 (İyileştirme — Lansman Öncesi):** GitHub Actions CI, `LICENSE`, `BRAIN.md`, vitrin ekran görüntüsü/demo (`batcave-launch-marketing`).

## 3. Her İyileştirme Sonrası Doğrula
Düzenlemeler bitince tekrar `python3 batcave.py audit .` çalıştırıp sağlık puanının `90+/100` seviyesine çıktığını kanıtla ve sonucu `batcave.py flush --kind daily` ile kaydet.
