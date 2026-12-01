# Tengri görselleştirici: v1 render önizleme notları

> Geçmiş kaydı. Burada adı geçen videolar 1 Aralık 2026'da Çöp Kutusu'na taşındı; kalan görsel ve betikler `visualizer/out/arsiv/` altında. Güncel durum: [durum](../durum.md).

Tarih: 1 Aralık 2026. Dal: `feat/tengri-visualizer` (push edilmedi, `master`'a birleştirilmedi). Kod: commit `54960ce`.

## Durum

- Canlı sahne sürümünün 24 saniyelik önizlemesi çizildi (parçanın 2:44'ünden).
- Dosyalar: `visualizer/out/v1-onizleme/` (tam kalite ve telefon kopyası). Git dışında.
- Tam 7 dakikalık video **çizilmedi**; önce v2 değişiklikleri istendi.
- 94 test geçiyor. Ayrı bir kod incelemesi yapıldı: kritik bulgu yok, iki önemli bulgu düzeltildi.

## Önizlemede olanlar

- Arkadan öne katmanlar: gök, iki nebula, semboller, göz, uzak dağ, sis, bulutlar, kartal, orta dağ, sis, ön kayalar, tepe, şaman.
- Çarklar döner, rünler çevrilir, iris döner, göz sakin bölümde kırpar, kartal sakin aralarda geçer.
- Müzik tepkisi: kick ışığı ve halka, asa ışığı, ışık zerreleri, alttaki frekans çizgileri.

## Ölçümler

| Ölçüm | Değer |
|---|---|
| Çizim hızı (kodlama dahil) | yaklaşık 48 kare/sn |
| Tam video | yaklaşık 4,5 dakikada, yaklaşık 870 MB |
| Bit hızı | yaklaşık 16 Mbit/s, 1920×1080, 30 fps |
| 5 karelik parlaklık oynaması | 2,5 / 255 (ekran çakmıyor) |

Önizlemeyi yeniden çizmek için:

```powershell
python -m visualizer.render preview --audio "C:\yol\1.Tengri.wav" --start 164 --seconds 24
```

## Geri bildirim

İlk (tek görselli) denemeden: gözden çıkan pulse ve alttaki görselleştirici iyi; arka planın dalgalanması kötü; semboller dönmeli, dağlar hareket etmeli, arka plan Astrix "Deep Jungle Walk" görseli gibi canlı olmalı.

v1 önizlemesinden sonra, v2 için istenenler:

- Arka plana, renk mantığını bozmadan renk değişimleri.
- Semboller daha sağlam olsun.
- Müzik görselleştirici daha sağlam olsun: altta çizgi çizgi çizilen bir motif, ritmi veren bir akış, renk değişimleri.
- Karar bekleyen soru: bütün Türk mitolojisi serisi için Remotion mu, yine görsel tabanlı yapı mı?

## Yapım ve inceleme kararları

| Karar | Yanlışsa bedeli |
|---|---|
| Kartal pozları kafa noktasından hizalanıyor | Sahne ayarında noktalar düzeltilir |
| Semboller için ışık ekleyen `add` karıştırması eklendi | Yok |
| Küçültülen katmanlar mipmap ile süzülüyor | Hafif yumuşama |
| Vurgu efektlerinin ölçüsü çözünürlükle ölçekleniyor; sakin müzikte de az sayıda ışık zerresi var | Shader sabitleri değişir |
| Semboller 1,2 kat büyük ve 1,7 kat güçlü; kartal yolu y=596; asa ışığı mor (0,35) | Sahne ayarı değişir |
| Yeşil fon temizlenirken kenar rengi şeklin içinden alınıyor (mor çizgi kalmasın diye) | Asa, püskül, kanat uçları biraz yumuşar |
| Dönen rünler yan dönünce sönüyor (dikey çizgi gibi görünüyordu) | Kısa süre kaybolurlar |
| Kenar boşlukları renkli fon yerine hesapla kontrol edildi | Yok |
| Kartal yalnızca 14 saniyelik geçişin ortalaması sakinse geçer: 3 geçiş (0:08, 2:48, 3:58), 4:13'ten sonra yok | Kartal seyrek; eşik gevşetilebilir |
| Göz yalnızca sakin bölümde kırpıyor; 4:14 ile 6:52 arasında kırpmıyor | Uzun süre açık kalır |
| Frekans çizgileri alt süsün üzerinden geçiyor | Süs biraz kapanır |
| 2 derecelik gök salınımı ve 3 piksellik bulut dalgası kaldı | Rahatsız ederse ayar değişir |
| İris kenarı yalnızca yakın kırpımlardan kontrol edildi | Hafif çift kenar görünebilir |
| Siyah yerine koyu gri fonlu katman uyarısız kabul ediliyor | Hafif perde; `layers_check.png` içinde görülür |
| Parçanın sonundaki hesap hassasiyeti kontrol edildi, değişiklik gerekmedi | Yok |

## Ertelenen küçük sorunlar

- Göz kırpma bazen kartalın girişiyle aynı anda oluyor (yaklaşık 2:49 ve 3:59).
- Işık zerreleri bazen bir karede belirip kayboluyor.
- Kapalı göz görselinin boyutu açık gözle karşılaştırılmıyor (şu an fark 1 piksel).
- `tengri.json` için kalıcı bir kenar boşluğu testi yok.

## Klasör düzeni değişikliği

Görseller `docs/thumbnails-feeling/` altından `art/` altına taşındı. Eski plan ve tasarım belgeleri eski yolları anar; güncel düzen [README](../../README.md) içinde.
