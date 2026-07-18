# Mythos Trance — Smoke Test Landing Page Tasarımı

**Tarih:** 2026-07-18
**Kaynak:** [docs/site-rehberi.md](../../site-rehberi.md)
**Durum:** Onaylandı, uygulama planına geçiliyor.

## Amaç

YouTube kanalı "Mythos Trance" izleyicilerine, GitHub Pages üzerinde barındırılan tek sayfalık statik bir site ile Türk mitolojisi temalı merch (tişört/duvar kağıdı) fikrine olan ilgiyi sıfır maliyetle ölçmek (smoke test / fake-door testi). Backend yok; e-posta toplama ve tıklama takibi üçüncü parti ücretsiz servislerle yapılır.

## Dosya yapısı

```
/index.html
/style.css
/script.js
/assets/img/tracks/<slug>.webp   — 13 karakter görselinin web-optimize kopyaları
/docs/site-rehberi.md            — orijinal içerik/strateji rehberi (referans)
/docs/thumbnails-feeling/        — ham orijinal görsel arşivi (siteye direkt kullanılmaz)
/docs/superpowers/specs/         — bu dosya ve gelecekteki tasarım dokümanları
/CLAUDE.md
```

- Build adımı yok. `index.html` + `style.css` + `script.js` doğrudan statik dosyalar; GitHub Pages repo root'undan yayınlanacak şekilde ayarlanacak (main branch, `/` klasörü).
- Görsel optimizasyonu tek seferlik bir hazırlık adımı: `docs/thumbnails-feeling/` altındaki ~2.9MB'lık PNG'ler, `/assets/img/tracks/` altına ~960px genişlikte WebP olarak dönüştürülüp kopyalanır. Orijinaller `docs/` altında ham arşiv olarak kalır, siteye dahil edilmez.

## Görsel seçimi (13 karakter)

Bazı karakterlerin birden fazla iterasyonu var (ör. `1.Tengri.png`, `1.1.Tengri.png`, `1.1.1Tengri.png`). **Varsayım:** en yüksek alt-sürüm numarası en son/en iyi iterasyonu temsil eder — bu varsayımla aşağıdaki dosyalar seçildi. Yanlışsa kolayca değiştirilebilir (dosya adı `/assets/img/tracks/` altında sabit kalacağı için sadece kaynak dosya değişir):

| # | Karakter | Kaynak dosya |
|---|----------|--------------|
| 1 | Tengri | `1.1.1Tengri.png` |
| 2 | Kayra Han | `2.Kayra Han.png` |
| 3 | Ülgen | `3.1.Ülgen.png` (ayrıca `3.Ülgen-Mobile.png` mevcut — mobil breakpoint'te hero arka planı için kullanılabilir, opsiyonel) |
| 4 | Kuyaş | `4.Kuyaş (2).png` |
| 5 | Umay | `5.Umay.png` |
| 6 | Ay Ata | `6.AyAta.png` |
| 7 | Yel Ana | `7.1.YelAna.png` |
| 8 | Mergen | `8.Mergen.png` |
| 9 | Tulpar | `9.Tulpar.png` |
| 10 | Asena | `10.Asena.png` |
| 11 | Kızağan | `11.Kızagan.png` |
| 12 | Albastı | `12.Albastı.png` |
| 13 | Erlik | `13.Erlik.png` |

`docs/thumbnails-feeling/RANDOM denemeler - Tengri iyi/` klasöründeki dosyalar erken deneme görselleri — kullanılmayacak.

## Görsel tema

Rehberin "şamanik/mistik" konseptiyle ve gerçek kapak sanatlarıyla (koyu lacivert/siyah zemin, karaktere özel vurgu rengi — Tengri: mavi/mor, Umay: gümüş-beyaz, Ülgen: altın) uyumlu **koyu & mistik** bir tema: koyu arka plan, karakter başına değişen glow/vurgu renkleri, süslü/rünik serif başlık tipografisi görsellerdeki başlık stiliyle uyumlu.

## Sayfa yapısı (tek sayfa, yukarıdan aşağıya)

1. **Header** — sabit üst bar: "MYTHOS TRANCE" logo metni + `#hikaye`, `#galeri`, `#koleksiyon` çapa linkleri.
2. **Hero** — rehberin ana başlık/alt başlığı; arka planda Tengri görseli (koyu overlay ile metin okunabilirliği), aşağı kaydırma ipucu.
3. **Hikâye & Dijital Sanat** (birleşik bölüm, `#hikaye` + `#galeri` aynı bölümde) — rehberde iki ayrı huni adımı olsa da aynı 13 görseli iki kez göstermemek için tek grid'de birleştirildi. Her kart: karakter görseli + isim + "Mix'teki N. Parçanın İlham Kaynağı" + kısa hikâye paragrafı. Tengri kartı rehberdeki örnek metni birebir kullanır; diğer 12 karakter için aynı üslupta (kadim Türk inancı, karakterin doğası, müzikteki karşılığı) taslak metinler yazılacak — kullanıcı sonra düzenleyebilir.
4. **Koleksiyon (Smoke Test)** (`#koleksiyon`) — 2-3 placeholder ürün kartı (CSS ile sade mockup kutuları, gerçek ürün fotoğrafı yok), her birinde "Koleksiyonu İncele" butonu.
5. **Modal** — rehberdeki "Mythos Sığınağına Hoş Geldiniz" dürüst bilgilendirme metni + e-posta formu.
6. **Footer** — minimal, YouTube kanalına dönüş linki.

## Etkileşim & tracking

- **CTA tıklama** → modalı açar + inline `onclick` ile GA4 event: `gtag('event', 'click_merch_test', {...})` (rehberdeki desen birebir).
- **Form gönderimi** → Formspree endpoint'ine `fetch` ile POST:
  - Başarılı: modal içinde teşekkür mesajı gösterilir (modal aniden kapanmaz), form temizlenir, GA4 `email_signup` event'i fırlatılır (rehberin asıl ölçmek istediği dönüşüm noktası).
  - Hata: kullanıcıya "bir şeyler ters gitti, tekrar deneyin" mesajı gösterilir, girilen e-posta silinmez.
- **GA4** ve **Microsoft Clarity** snippet'leri `<head>`'e rehberdeki haliyle eklenir, placeholder ID'lerle (`G-XXXXXXXXXX`, `YOUR_CLARITY_PROJECT_ID`).
- 13 karakter görseli `loading="lazy"` ile yüklenir (performans).

## Deploy öncesi kullanıcının dolduracağı placeholder'lar

Bunlar kodda placeholder olarak bırakılacak, uydurulmayacak:
- GA4 Measurement ID
- Microsoft Clarity Project ID
- Formspree form endpoint'i (ücretsiz hesap açılıp form oluşturulmalı)

## Kapsam dışı

- Gerçek ödeme/checkout akışı (bilinçli olarak yok — fake-door testi).
- Otomatik test altyapısı (statik pazarlama sayfası için gereksiz; doğrulama manuel yapılacak: yerelde açıp huniyi uçtan uca tıklamak, test formu göndermek, konsolu kontrol etmek).
- Çok sayfalı yapı / Volume 2 (Yunan) / Volume 3 (Mısır) — ileride aynı HTML iskeleti yeniden kullanılarak eklenecek, bu spec kapsamında değil.
