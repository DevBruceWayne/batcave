---
name: batcave-recall
description: Tahmin yürütmeden önce yerel Batcave SQLite FTS5 hafızasında geçmiş kararları, hata çözümlerini ve mimari kuralları arar.
---

# Batcave Recall — Hafıza Geri Çağırma

Ham sohbet geçmişini taramak yerine önceki mimari kararları, hata kök nedenlerini ve kuralları milisaniyede çek.

## Komut
```bash
python3 batcave.py recall "<anahtar kelimeler>" --limit 5
```

## Kurallar
1. Dosya adı, hata kodu veya modül adı gibi net kelimelerle ara.
2. Tüm vault yerine yalnızca dönen en alakalı 1-3 Markdown kartını oku.
