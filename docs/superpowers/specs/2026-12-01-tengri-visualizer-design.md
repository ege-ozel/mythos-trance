# Tengri visualizer: kısa tasarım

> **Eski sürüm.** Yerini [canlı sahne belgesi](2026-12-01-tengri-living-scene-design.md) aldı.

## Amaç

Mythos Trance YouTube kanalındaki Tengri parçası için, hazır kapak görseli üzerinde hareket eden bir video. Sürekli akan bir ambiyans katmanının üstüne müziğe tepki veren birkaç vurgu biner (konuştuğumuz C seçeneği).

## Girdiler

- **Görsel:** `docs/thumbnails-feeling/1.1.1Tengri.png`, 1672×941. En yeni Tengri sürümü olduğu için seçtim.
- **Parça:** `1.Tengri.wav`, 7:00, 48 kHz, 24 bit stereo. Yolu komut satırından verilir, repoya yazılmaz.

## Ekranda ne olacak

**Sürekli akan katman**

- Gözün iki yanındaki nebula kolları yavaşça akar.
- Yıldızlar kırpışır.
- Göz çevresindeki ışık yavaş bir nefes gibi artıp azalır.
- Dağların üstünde ince bir sis gezer.

**Müziğe tepki veren üç vurgu**

1. **Kick:** göz bebeği ve iris parlar, gözden dışarı ince bir ışık halkası yayılır, asanın ucundaki ışık hafifçe eşlik eder.
2. **Bass:** nebulanın bükülmesi ve parlaklığı artar.
3. **Frekans çizgileri:** alttaki süslemenin üzerinde, ortadaki nazar boncuğundan iki yana simetrik açılan ince çizgiler.

**Parçanın akışı**

Genel yoğunluk müziğin enerjisini izler. Ölçtüğüm yaklaşık bölümler:

| Zaman | Bölüm | Görüntü |
| --- | --- | --- |
| 0:00–0:56 | Giriş | Sakin, yavaşça uyanır |
| 0:56–2:48 | Ana bölüm (1:50 civarında kısa duraklama) | Vurgular tam güçte |
| 2:48–3:02 | Ara | Yalnız ambiyans |
| 3:02–3:58 | Ana bölüm | Vurgular tam güçte |
| 3:58–4:54 | Uzun ara | Sakinleşir, sona doğru yükselir |
| 4:54–6:40 | Final | En yoğun hal |
| 6:40–7:00 | Çıkış | Söner |

Bu saatler koda yazılmaz; yoğunluk ses analizinden otomatik çıkar. Parçanın temposu yaklaşık 137 BPM (kick aralığı 0,437 sn civarı). Vurgular yine de sabit bir metronoma değil, algılanan vuruşlara bağlanır.

## Hedefler

- 1920×1080, 30 fps, H.264 video ve parçanın sesi, baştan sona 7 dakika. 30 fps benim kararım.
- Tam render'dan önce istenen saniyeden 20 saniyelik deneme videosu ve tek kare çıktısı.
- Başlıklar ("MYTHOS TRANCE", "TEŇGRİ") yerinde ve net kalır.
- Aynı girdi aynı videoyu üretir.
- Diğer tanrılar için motor değişmez; yeni bir ayar dosyası (gerekirse maske görseli) eklenir.

## Kapsam dışı

Diğer tanrıların sahneleri, 3D derinlik, kamera yakınlaşması, arayüz, YouTube'a yükleme, dikey (Shorts) sürüm.

## Olmaması gerekenler

- Yazıların dalgalanması veya bulanıklaşması.
- Görseli örten, her yerde zıplayan sıradan çubuk visualizer görünümü.
- Her vuruşta tüm ekranın çakması. Parlama göz çevresiyle sınırlı kalır.
- Gözle fark edilen döngü tekrarı.
- Gözün veya şaman figürünün şeklinin bozulması.

## Yaklaşımlar

| Yol | Artı | Eksi | Karar |
| --- | --- | --- | --- |
| Python + GPU shader | Piksel bükme ve parlamaya uygun, uzun render'da en hızlı olmasını bekliyorum (ölçülmedi) | Canlı önizleme yok | **Seçildi** (önerdim, parçayı gönderdin) |
| Remotion | Canlı önizleme | Headless Chrome ile render, daha yavaş olmasını bekliyorum | Elendi |
| Blender | Gerçek 3D derinlik | Düz görsel için ağır ve yavaş | Elendi |

## Yapı

```
visualizer/
  render.py          komut satırı: tek kare, deneme, tam render
  audio.py           sesten kare başına değerler (kick, bass, bantlar, enerji)
  engine.py          ekransız ModernGL çizimi, FFmpeg'e aktarım
  shaders/           efektler
  scenes/tengri.json görsel yolu, göz merkezi, maskeler, efekt ayarları
  tests/
  README.md
```

- Python 3.12, `moderngl`, `numpy`, `scipy`, `soundfile`, `Pillow`, `imageio-ffmpeg`. Hepsi bu bilgisayarda kurulu görünüyor.
- Çıktılar `visualizer/out/` altına gider ve git dışında kalır. Kapak görselleri de şimdiki gibi git dışında kalır.
- GitHub Pages bu reponun kökünü yayınlıyor: kod push edilirse herkese açık olur.

## Tamam sayılma ölçütü

- Ses analizi, vuruş zamanları bilinen yapay bir sinyalde doğru sonuç verir.
- Yazı maskesindeki pikseller kareler arasında değişmez.
- 20 saniyelik denemeyi izleyip onaylarsın; tam render ondan sonra yapılır. Render süresi deneme sırasında ölçülür.
- Tam videonun süresi ve ses eşlemesi parçayla uyuşur.

## Uygulayana bırakılanlar

Vuruş algılama yöntemi, maskelerin çizilme biçimi, efektlerin sayısal ayarları, büyütme filtresi ve kodlayıcı ayarları.
