# Visualizer

Bir tanrının kapak görselini, parçasına tepki veren 1920×1080, 30 fps bir videoya çevirir.

## Gerekenler

- Python 3.12 ve OpenGL 3.3 destekli ekran kartı
- `requirements.txt` içindeki paketler (FFmpeg, `imageio-ffmpeg` ile gelir)

```powershell
pip install -r visualizer/requirements.txt
```

Kapak görseli git'te tutulmaz; `scenes/tengri.json` onu `docs/thumbnails-feeling/` altında arar.

## Komutlar

Hepsi repo kökünden çalışır. `--audio` parçanın WAV dosyasıdır.

Sesin 10 saniyelik özeti (kick sayısı, bass, enerji):

```powershell
python -m visualizer.render report --audio "C:\yol\parca.wav"
```

190. saniyeden tek kare (`--debug-masks` maskeleri ve noktaları gösterir):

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

## Başka bir tanrı eklemek

1. `scenes/tengri.json` dosyasını yeni adla kopyala.
2. `image` ve `source_size` değerlerini yeni görsele göre değiştir (`image`, JSON dosyasının klasörüne göredir).
3. Tüm koordinatlar kaynak görselin pikselleriyle yazılır: `points`, `masks` ve `spectrum`.
4. `still --debug-masks --scene visualizer/scenes/yeni.json` ile maskeleri kontrol et.

Maskeler: `title_boxes` içindeki parlak pikseller (yazılar) hiç değişmez; `nebula` akar, `sky` yıldız kırpıştırır, `fog` sis alır; `keep_eye` ve `keep_figure` bükülmeye karşı korunur.

`effects` içindeki `flow_px`, `bass_flow_px`, `ring_speed` ve `ring_reach` çıktı pikselidir.

## Testler

```powershell
python -m unittest discover -s visualizer/tests -t . -v
```
