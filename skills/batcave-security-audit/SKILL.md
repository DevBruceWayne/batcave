---
name: batcave-security-audit
description: Ücretsiz ve yerel güvenlik denetimi: sır sızıntısı (.env/API key), OWASP temel açıkları, yetkilendirme, SQL/XSS enjeksiyonu ve bağımlılık risklerini kontrol eder.
---

# Batcave Security Audit — Yerel Güvenlik Kalkanı

Hiçbir ücretli araç gerektirmeden her commit ve yayın öncesi uygulanacak 5 temel güvenlik kapısı:

## 1. Sır ve Anahtar Hijyeni (P0)
- `.env`, `.env.local`, özel SSH/TLS anahtarları kesinlikle `.gitignore` içinde olmalı.
- Kaynak kodda hardcoded `sk-`, `ghp_`, `AKIA`, `AIza` veya veritabanı şifresi bulunmamalı.
- Kazara commitlenmiş bir anahtar varsa sadece dosyadan silmek yetmez; anahtarı sağlayıcı panelinden derhal **iptal et (revoke/rotate)**.

## 2. Girdi Doğrulama & Enjeksiyon Koruması
- SQL sorgularında asla string birleştirme yapma; daima parametreli sorgu (`?` / `$1`) veya ORM kullan.
- Kullanıcıdan gelen HTML/Markdown çıktısını sanitize etmeden DOM'a basma (`innerHTML` yerine `textContent` veya güvenli escape).
- Shell komutlarına kullanıcı girdisi veriliyorsa kabuk enjeksiyonuna karşı argüman dizisi (`subprocess.run([...])`) kullan.

## 3. Yetkilendirme & API Sınırları
- Her korunan endpoint'te kimlik doğrulama + kaynak sahipliği (IDOR kontrolü) sunucu tarafında doğrulanmalı.
- Dışa açık tüm API ve LLM uçlarına **rate limit** ve **maksimum payload boyutu** ekle.

## 4. Bağımlılık & CORS
- `npm audit` / `pip-audit` ile kritik açıkları kontrol et.
- Üretimde `Access-Control-Allow-Origin: *` yerine yalnızca izinli alan adlarını tanımla.
