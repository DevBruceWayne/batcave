# BRAIN — Yerel Yapay Zeka İkinci Beyin & Proje Kontrol Paneli

## Aktif Kurallar & Odak
- Her hafıza kartını atomik tut (`1.500` token altı) ki oturum başlangıç brifingleri keskin kalsın.
- Ham logları, API anahtarlarını veya `.env` gizli bilgilerini kesinlikle Markdown notlarına yazma.
- 4 katmanlı maliyet kalkanını uygula: büyük kararlar üst modelde, tarama hafif modelde, test/lint yerelde 0 tokenla, hafıza diskte.
- Geçmiş bir kararı veya hatayı yeniden araştırmadan önce `python3 batcave.py recall "<konu>"` çalıştır.
- Her yeni projeye kod yazmadan önce `batcave-architect` ile mimari/framework kararını sabitle.

## Klasör Haritası
- `decisions/` — Mimari Karar Kayıtları (ADR)
- `bugs/` — Hata kök nedenleri ve kalıcı çözümler
- `daily/` — Günlük yapısal ilerleme kayıtları
- `atoms/` — Tekrar kullanılabilir mühendislik desenleri
- `projects/` — Aktif ürün, yol haritası ve lansman planları
