# Supabase Email Capture — Design

**Tarih:** 2026-07-22
**Kaynak:** Formspree yerine Supabase kullanma kararı (kullanıcı: "emails ve maybe some other things" Supabase/Cloudflare'de tutulacak)
**Durum:** Onaylandı, uygulama planına geçiliyor.

## Amaç

Smoke-test modalındaki e-posta toplama formunu Formspree yerine Supabase'e bağlamak — kullanıcı kendi verisine (e-posta listesine) sahip olsun, ücretsiz planda kalınsın, ileride başka veri/alan eklenebilsin.

## Supabase tarafı (kullanıcı tarafından dashboard'da zaten kuruldu)

- Proje oluşturuldu, `signups` tablosu:
  - `id` — uuid, primary key, default `gen_random_uuid()` (Supabase varsayılanı)
  - `email` — text, **NOT NULL**, **UNIQUE** (mükerrer kayıt engeli)
  - `created_at` — timestamptz, default `now()` (Supabase varsayılanı)
- Row Level Security **açık**, tek policy: `Allow public insert` — sadece `INSERT`, `anon` rolü için, `WITH CHECK (true)`. SELECT/UPDATE/DELETE anon için yok — kimse mevcut e-postaları client'tan okuyamaz/değiştiremez/silemez.
- Proje ayarında **"Enable automatic RLS"** event trigger'ı açık — ileride eklenecek yeni tablolar da varsayılan olarak RLS korumalı gelir.
- API URL (`https://<proje-ref>.supabase.co`) ve Publishable (anon) key kullanıcıda mevcut; kodda placeholder olarak kalacak, gerçek değerler deploy öncesi kullanıcı tarafından girilecek (GA4/Clarity ile aynı disclosed-placeholder deseni).

## Kod tarafı — script.js değişikliği

Mevcut Formspree entegrasyonu (`FORMSPREE_ENDPOINT` + `fetch` + tek başarılı/başarısız ayrımı) tamamen kaldırılıyor, yerine:

- Yeni placeholder sabitler: `SUPABASE_URL` (örn. `https://YOUR_PROJECT_REF.supabase.co`) ve `SUPABASE_ANON_KEY`.
- İstek: `fetch(SUPABASE_URL + '/rest/v1/signups', { method: 'POST', headers: {...}, body: JSON.stringify({ email: email }) })`
  - Header'lar: `apikey`, `Authorization: Bearer <key>`, `Content-Type: application/json`, `Prefer: return=minimal` (satır geri dönmesine gerek yok, RLS zaten insert-only).
- Yanıt işleme — üç durum:
  1. **`response.status === 201`** (başarılı ekleme) → mevcut teşekkür mesajı gösterilir, form temizlenir, GA4 `email_signup` eventi fırlatılır (davranış Formspree sürümüyle aynı).
  2. **`response.status === 409`** (UNIQUE ihlali — bu e-posta zaten kayıtlı) → dostça bir mesaj: *"Bu e-posta zaten listede — merak etmeyin, sıradasınız!"* GA4 eventi **tekrar fırlatılmaz** (aynı kişi iki kez sayılmasın).
  3. **Diğer tüm durumlar** (ağ hatası, yanlış/eksik key, RLS yanlış kurulmuşsa 401/403 vb.) → mevcut genel hata mesajı ("Bir şeyler ters gitti, lütfen tekrar deneyin.").
- İstemci tarafı e-posta regex doğrulaması (`isValidEmail`) aynen korunur — geçersiz girişte hiç network isteği atılmaz.

## Spam/kötüye kullanım koruması (bu aşama için kapsam)

Şu an için tek koruma: `email` sütunundaki **UNIQUE** kısıtı (aynı adres tekrar tekrar eklenemez). Cloudflare Turnstile gibi bir CAPTCHA katmanı bilinçli olarak **eklenmiyor** — smoke test düşük trafikte, gerçek spam görülürse eklenecek (YAGNI). Bu, kullanıcının onayladığı bir kapsam kararı.

## Yeni dosya: docs/supabase-schema.sql

Dashboard'da UI ile kurulan şemayı (tablo + RLS policy + otomatik-RLS trigger açıklaması) SQL olarak belgeleyen, **çalıştırılması gerekmeyen** bir referans dosyası — ileride şema kaybolursa veya başka bir projede yeniden kurulması gerekirse kaynak olarak kullanılır.

## CLAUDE.md güncellemesi

Deploy checklist'teki Formspree satırı çıkarılır, yerine:
- Supabase Project/API URL (`SUPABASE_URL` placeholder)
- Supabase Publishable (anon) key (`SUPABASE_ANON_KEY` placeholder)

eklenir.

## Kapsam dışı

- Cloudflare Turnstile / herhangi bir CAPTCHA katmanı.
- Hangi CTA/üründen modalın açıldığının kaydedilmesi (sadece e-posta + zaman damgası tutuluyor).
- Hosting değişikliği (Cloudflare Pages'e geçiş) — bu tamamen ayrı bir konu, bu spec sadece backend/veri katmanını kapsıyor.
- Supabase JS SDK kullanımı — düz `fetch` ile REST çağrısı yapılıyor, ekstra kütüphane yok.
