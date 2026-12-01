# Ülgen (3. video): katmanlar

Tarih: 1 Aralık 2026. Kapak: `art/kapaklar/3.Ülgen.png`. Tanım: `visualizer/series/gods/ulgen.json`. Sahne: `visualizer/scenes/ulgen.json` (üretilir, elle değiştirilmez).

## Durum

Dokuz görsel `art/katmanlar/ulgen/` altında; hepsi ilk denemede kabul edildi ("Gemini Görsel MYTHOS TRANCE" sohbeti). Sahne yükleniyor, kontrol sayfası (`out/ulgen/layers_check.png`) ve iki tek kare (`kare_025.png`, `kare_070.png`) çizildi. Önizleme: `out/ulgen/ulgen_preview.mp4` (parçanın 36–74. saniyeleri) ve 720p kopyası `ulgen_preview_720p.mp4`. Kullanıcı önizlemeyi onayladı, dağ hareketini artırttı. Tam video: `out/ulgen/ulgen_full.mp4` (4:39, 1080p) ve `ulgen_full_telefon.mp4` (720p). **Kullanıcının izleyip karar vermesi bekleniyor.** Dağ ayarının kısa denemesi: `ulgen_dag_preview.mp4`.

## Önizlemede görülen (asistanın gözlemi, kullanıcı görüşü değil)

- Işıklı taht gelince (54–61. sn) alttaki "ÜLGEN" yazısı zor seçiliyordu; katmanlar koyultuldu ve önizleme yenilendi, iki karede yazı okunuyor.
- Işıklı tahtta gözler `flare: 1.6` ile düz beyaz-sarı leke oluyor; daha düşük değer denenebilir.
- Ana bölümler (sn): 40–62, 67–78, 81–101, 108–119, 121–149, 168–187, 189–221, 232–260.

| Katman dosyası | İndirilen dosyanın adı | Hareket |
|---|---|---|
| `01-gok.png` | Cinematic Stars and Wispy Nebulae | hafif salınım, yıldız kırpışması |
| `02-girdap-sol.png` | Golden Spiral Nebula Vortex | güneş ve sarmal kendi merkezinde döner (`spin`, `planets`) |
| `03-girdap-sag.png` | Golden Spiral Nebula in Darkness | aynı, ters yönde |
| `04-simsek-sol.png` | Golden Fractal Lightning Network | güneşin altından başlayıp çizilir (`draw`) |
| `05-simsek-sag.png` | Golden Lightning Web on Black | aynı |
| `06-bulutlar.png` | Golden-Edged Clouds Framing Darkness | yatay süzülme; şekli büken `ripple` kapalı |
| `07-daglar.png` | Golden-Rimmed Mountain Temple Valley | yatay süzülme (18 px, 23 sn) ve alttan yaklaşıp uzaklaşma (%1,8, 17 sn); sekme yok. İlk hali (6 px, 47 sn) kullanıcıya duruyor gibi geldi |
| `08-taht.png` | Golden God-King on the Throne | nefes, gözler söner/parlar |
| `09-taht-isikli.png` | Radiant Rune Throne on Emerald Green | tahtın ışıklı hali (`morph`, 8 barda bir) |

## Elle yapılan işlemler (yeniden `intake` yapılırsa tekrarlanmalı)

1. `09-taht-isikli.png` manifestte katman değil (`extra` anahtarı), `intake` almaz. 1670×941 geldi; `08-taht.png` boyutuna (1671×941) büyütülüp elle yazıldı. Silüet örtüşmesi %99,2, kayma 1 pikselin altında.
2. İki taht görselinde asa başlığının halka boşlukları koyu yeşil geldi: merkez (598, 198), yarıçap 40 içinde `G - max(R, B) > 45` olan pikseller zemin yeşiline çevrildi. Halkanın sağ altında küçük bir kızıl-kahve leke kaldı. Asıllar İndirilenler'de.

3. Başlık okunsun diye iki taht görselinde yazının arkası koyultuldu (kullanıcı onayladı): çarpan normal tahtta 0,6, ışıklıda 0,4; y 585'ten 685'e yumuşak geçiş, merkez x 820, yatayda ±420 tam, 550'de sıfır; yeşil zemine dokunulmadı. Gölgesiz halleri `art/denemeler/ulgen/08-taht-golgesiz.png` ve `09-taht-isikli-golgesiz.png` (1 ve 2. işlem uygulanmış).

4. Pencere ışıkları ve madalyon (kullanıcı istedi): `art/denemeler/ulgen/pencere-ve-madalyon.py` (repo kökünden `python <dosya>`; yalnız işlemci). Kaynağı `art/denemeler/ulgen/*-sondurulmemis.png` (1–3. işlemler uygulanmış). 07, 08 ve 09-taht-isikli içindeki 55 pencereyi sıcak köze söndürür, ışıklarını `09-pencere-dag.png` ve `10-pencere-taht.png` katmanlarına yazar; `11-madalyon.png` kapaktan kesilir. Sahnede pencereler `light_wave` ile 3,9 sn'lik dalga halinde söner ve parlar, dağ ve tahtı `follow` ile izler.
   - Başlık kutularından alt süsün yan şeritleri çıkarıldı; boncuk (836, 881) madalyonla eş merkezli yapıldı.
   - Pencere konumları betiğin içinde; dağ veya taht görseli değişirse yeniden işaretlenmeli.
   - Pencereler gerçek anlamda rastgele kırpışmıyor, fazları konuma göre değişiyor. Rastgele titreme motor eki ister.
   - Deneme: `out/ulgen/ulgen_pencere_preview.mp4` (44–66. saniyeler). `ulgen_full.mp4` bu değişikliklerle ve üç renkli uçlarla yeniden çizildi (1 Aralık 2026 21:13); **kullanıcının izlemesi bekleniyor**.

## Yerleşim (ölçülen)

- Güneşler kapaktaki yerine ve boyuna `scale`/`origin`/`target` ile oturtuldu (0,76 ve 0,84).
- Sağ şimşek 32 piksel sola, 28 piksel yukarı alındı; sol şimşek ve taht olduğu yerde.

## Sahne için verilen kararlar (onaylanmadı)

- Altın ile mor gradyan (bazı bölümlerde alt motif mora döner); 8 çizilen sembol, yerleri ince ayar görmedi.
- Uçan ada katmanı yok: kapakta ada yok.

## Motor eki: çizim ucunun rengi

Kullanıcı onayıyla eklendi: `draw` altında isteğe bağlı `"tip_colours": [[r, g, b], ...]` (0–255); her çizim sıradaki rengi alır, verilmezse eski mavi-beyaz. Değişen dosyalar: `shaders/layer.frag` (`u_tip_colour`), `veins.py` (`DrawClock` rengi üçüncü değer olarak verir), `engine.py`, `tests/test_veins.py`. Tüm testler geçti (250), commit yok.

Kullanıcı üç rengin de olmasını istedi: altın `[255, 219, 122]`, beyaz `[255, 250, 238]`, mavi `[191, 240, 255]`. Sıra: 0:40 altın, 1:07 beyaz, 1:20 mavi, 1:47 altın, 2:01 beyaz, 2:48 mavi, 3:08 altın, 3:35 beyaz, 3:52 mavi. Karşılaştırma videosu: `out/ulgen/ulgen_yildirim_renkleri_720p.mp4`.
