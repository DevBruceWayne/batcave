---
name: batcave-debugger
description: Tahmin yürütmeden, sistematik kök neden analiziyle hata ayıklar ve çözülen hatayı tekrar etmemesi için Batcave hafızasına kaydeder.
---

# Batcave Debugger — Sistematik Kök Neden Hata Ayıklama

Hata gördüğünde rastgele kod değiştirip deneme-yanılma yapma. Şu 5 adımı izle:

1. **Önce Hafızaya Bak:** `python3 batcave.py recall "<hata mesajı>"` ile bu hata daha önce çözüldü mü kontrol et.
2. **Minimum Yeniden Üretim (Repro):** Hatayı tek komutla veya tek testle güvenilir biçimde yeniden üret.
3. **Kök Nedeni İzole Et:** Belirtiyi (symptom) değil, hatayı üreten gerçek kaynağı (veri tipi, yarış durumu, ortam değişkeni, sınır koşulu) bul.
4. **Minimal & Kalıcı Düzeltme:** Yalnızca kök nedeni çözen en temiz değişikliği yap ve regresyon testi ekle.
5. **Bir Daha Yaşama (`flush`):**
   ```bash
   python3 batcave.py flush --kind bug --title "Kısa Hata Başlığı" --body "Belirti, kök neden ve doğrulanan kalıcı çözüm." --tags "bugfix"
   ```
