# Visualizer

Bir tanrının kapak görselini, parçasına tepki veren 1920×1080, 30 fps bir videoya çevirir.

## Klasörler

| Yol | İçinde ne var |
|---|---|
| `art/kapaklar/` | Tanrı kapakları (git dışında; site görselleri de buradan üretilir) |
| `art/katmanlar/<tanrı>/` | Sahne katmanları (git dışında) |
| `art/denemeler/` | Kullanılmayan deneme görselleri (git dışında) |
| `visualizer/` | Kod; `scenes/` sahne ayarları, `shaders/` GPU kodu, `tests/` testler |
| `visualizer/notlar/` | [v1 önizleme notları](notlar/v1-onizleme.md) ve [katman talimatları](notlar/katman-talimatlari.md) |
| `visualizer/out/` | Render çıktıları (git dışında); `v1-onizleme/` ilk deneme, `arsiv/` ara kareler |

## Gerekenler

- Python 3.12 ve OpenGL 3.3 destekli ekran kartı
- `requirements.txt` içindeki paketler (FFmpeg, `imageio-ffmpeg` ile gelir)

```powershell
pip install -r visualizer/requirements.txt
```

Kapak ve katman görselleri git'te tutulmaz; `scenes/tengri.json` onları `art/` altında arar. Katmanların nasıl üretildiği [katman talimatlarında](notlar/katman-talimatlari.md).

## Komutlar

Hepsi repo kökünden çalışır. `--audio` parçanın WAV dosyasıdır.

Sesin 10 saniyelik özeti (kick sayısı, bass, enerji):

```powershell
python -m visualizer.render report --audio "C:\yol\parca.wav"
```

190. saniyeden tek kare:

```powershell
python -m visualizer.render still --audio "C:\yol\parca.wav" --at 190
```

172. saniyeden 20 saniyelik deneme videosu:

```powershell
python -m visualizer.render preview --audio "C:\yol\parca.wav" --start 172 --seconds 20
```

Tüm parça:

```powershell
python -m visualizer.render full --audio "C:\yol\parca.wav"
```

Çıktılar `visualizer/out/` altına yazılır; `--out` ile başka yer seçilir. Hata veya Ctrl+C ile yarıda kalan render dosya bırakmaz; konsolu kapatmak gibi zorla durdurmalarda `.partial.mp4` kalabilir. Hedef video bir oynatıcıda açıksa yenisi `_2` gibi numaralı bir adla kaydedilir.

Katmanların ayıklanışını kontrol etmek (parça gerekmez; `visualizer/out/layers_check.png`):

```powershell
python -m visualizer.render layers
```

## Başka bir tanrı eklemek

1. Katmanları üret ve ayrı bir klasöre koy.
2. `scenes/tengri.json` dosyasını yeni adla kopyala; `layers_dir`, `cover` ve `canvas` (kapağın boyutu) değerlerini değiştir.
3. `layers` listesi arkadan öne sıralıdır. Her katmanda `origin` (katmanın pikseli) tuvaldeki `target` noktasına `scale` ölçeğiyle oturur.
4. `key`: katı nesneler için `green`, ışıklar için `black`, gökyüzü için `opaque`.
5. `motions`: `drift`, `breathe`, `sway`, `spin`, `flip`, `bass_lift`, `kick_flare`, `energy_glow`. `follow` bir katmanı diğerine bağlar.
6. `layers` komutuyla kenarları, `still` ile yerleşimi kontrol et.

Başlıklar kapaktaki `titles.boxes` kutularından, semboller `extract: symbols` listesinden sökülür. `accents` içindeki ölçüler 1920 genişliğe göredir.

## Testler

```powershell
python -m unittest discover -s visualizer/tests -t . -v
```
