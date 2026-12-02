---
name: batcave-architect
description: Yeni bir projeye kod yazmadan önce doğru mimariyi, framework'ü, veritabanını ve klasör yapısını seçmek için karar matrisi uygular ve ADR kaydeder.
---

# Batcave Architect — Mimari ve Framework Seçim Becerisi

Kod yazmaya başlamadan önce bu protokolü uygula. Amaç ilk günden gereksiz karmaşıklık (over-engineering) kurmadan, 10.000+ kullanıcıya kadar temiz büyüyebilen en sade mimariyi seçmektir.

## 1. 4 Soruluk Proje Netleştirme
1. **Ürün tipi ne?** (Statik/interaktif web aracı, SaaS web uygulaması, mobil uygulama, CLI/otomasyon veya API servisi)
2. **Veri modeli ne kadar ilişkisel?** (Tek kullanıcılı dosya/SQLite mı, çok kiracılı Postgres mi?)
3. **Ekip ve makine kısıtı ne?** (Tek geliştirici + 16 GB laptop ise mikroservis ve Kubernetes yasak; modüler monolit seç.)
4. **İlk çalışan sürüm (MVP) 48-72 saatte nasıl ayağa kalkar?**

## 2. Framework & Stack Karar Matrisi

| İhtiyaç | Önerilen Stack | Neden? |
|---|---|---|
| Etkileşimli harita, simülasyon, tek sayfalık araç | **Saf HTML + CSS + Vanilla JS** | `0` build adımı, anında yükleme, sıfır bakım yükü. |
| İçerik + SEO + hızlı SaaS web ürünü | **Next.js (App Router) + TypeScript + Postgres (Supabase/Neon)** | Tek repoda frontend + API + auth + ORM, hızlı teslimat. |
| Yüksek hızlı API / yapay zeka backend'i | **Python FastAPI** veya **Node/TypeScript (Hono/Fastify)** | Güçlü tip doğrulama (Pydantic/Zod), kolay async akış. |
| Mobil uygulama (iOS + Android) | **React Native (Expo)** | Tek kod tabanı, hızlı iterasyon; ağır native modül gerekmedikçe ayrı ekip gerektirmez. |
| Yerel CLI / ajan motoru / veri hattı | **Saf Python 3.11+ (stdlib + SQLite FTS5)** veya **Go** | Sıfır dış bağımlılık, sıfır daemon, tek komutla taşınabilirlik. |

## 3. Zorunlu Çıktı: Mimari Karar Kaydı (ADR)
Karar verildikten sonra mutlaka kalıcı hafızaya kaydet:
```bash
python3 batcave.py flush --kind decision --title "Proje Mimari & Stack Kararı" --body "Seçilen stack, neden seçildiği, reddedilen alternatifler ve ilk sürüm sınırları." --tags "mimari,stack"
```
