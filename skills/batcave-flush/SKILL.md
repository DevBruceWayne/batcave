---
name: batcave-flush
description: Kalıcı mimari kararları, hata kök nedenlerini veya günlük ilerleme kartlarını Batcave Obsidian vault'una yazar ve SQLite FTS5 indeksini günceller.
---

# Batcave Flush — Kalıcı Hafıza Kaydı

Anlamlı bir görev tamamlandığında sonraki oturumların aynı araştırmayı tekrar etmemesi için çalıştır.

## Komutlar
```bash
python3 batcave.py flush --kind decision --title "Kısa Başlık" --body "Bağlam, karar ve ödünleşimler." --tags "mimari"
python3 batcave.py flush --kind bug --title "Hata Kök Nedeni" --body "Belirti, kök neden ve kalıcı çözüm." --tags "bugfix"
python3 batcave.py flush --kind daily --title "Kilometre Taşı" --body "Ne tamamlandı, sırada ne var."
```

## Kurallar
- Her kartı atomik tut (`1.500` token altı).
- API anahtarları, tokenlar veya `.env` sırlarını kesinlikle notlara yazma.
