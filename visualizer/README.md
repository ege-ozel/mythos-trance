# Visualizer

Bir tanrının kapak görselini, parçasına tepki veren 1920×1080, 30 fps bir videoya çevirir.

## Klasörler

| Yol | İçinde ne var |
|---|---|
| `art/kapaklar/` | Tanrı kapakları (git dışında; site görselleri de buradan üretilir) |
| `art/katmanlar/<tanrı>/` | Sahne katmanları (git dışında) |
| `art/denemeler/` | Kullanılmayan deneme görselleri (git dışında) |
| `visualizer/` | Kod; `scenes/` sahne ayarları, `shaders/` GPU kodu, `series/` yeni tanrı hazırlama araçları (`python -m visualizer.series`), `tests/` testler |
| `visualizer/notlar/araclar/` | Tek seferlik yardımcı betikler: kapağa oturtma, anahtar onarma, simetri (kullanım her dosyanın başında) |
| `visualizer/notlar/` | Önce [durum ve klasör haritası](notlar/durum.md); ayrıca [seri otomasyonu](notlar/seri-otomasyonu.md), [katman talimatları](notlar/katman-talimatlari.md) ve `gecmis/` |
| `visualizer/out/` | Render çıktıları (git dışında): her tanrının kendi klasörü, eskiler `arsiv/` |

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

Çıktılar `visualizer/out/<tanrı>/` altına yazılır; `--out` ile başka yer seçilir. Hata veya Ctrl+C ile yarıda kalan render dosya bırakmaz; konsolu kapatmak gibi zorla durdurmalarda `.partial.mp4` kalabilir. Hedef video bir oynatıcıda açıksa yenisi `_2` gibi numaralı bir adla kaydedilir.

Katmanların ayıklanışını kontrol etmek (parça gerekmez; `visualizer/out/<tanrı>/layers_check.png`):

```powershell
python -m visualizer.render layers
```

## Başka bir tanrı eklemek

1. Katmanları üret ve ayrı bir klasöre koy.
2. `scenes/tengri.json` dosyasını yeni adla kopyala; `layers_dir`, `cover` ve `canvas` (kapağın boyutu) değerlerini değiştir.
3. `layers` listesi arkadan öne sıralıdır. Her katmanda `origin` (katmanın pikseli) tuvaldeki `target` noktasına `scale` ölçeğiyle oturur.
4. `key`: katı nesneler için `green`, ışıklar için `black`, gökyüzü için `opaque`.
5. `motions`: `drift`, `breathe`, `sway`, `spin`, `flip`, `bass_lift`, `kick_flare`, `energy_glow`. `follow` bir katmanı diğerine bağlar. `spin` ve `flip` için `surge: 4` yazılırsa her ana bölümde 8 barda bir dönüş kısa bir an 4 katına çıkar.
6. `layers` komutuyla kenarları, `still` ile yerleşimi kontrol et.

Başlıklar kapaktaki `titles.boxes` kutularından sökülür. `accents` içindeki ölçüler 1920 genişliğe göredir.

Semboller kodla çizilir: `draw: symbols` listesinde her öğeye bir `shape` verilir: madalyonlar (`ram_horn`, `swirl`, `star`, `eye`, `tree`, `wolf_mouth`, `drum`, `sun`, `spiral`, `hooks`) veya "Kök Teŋri" harflerinden biri. Eski yol, kapaktan sökme (`extract: symbols`), hâlâ çalışır.

### Renk ve alt motif

İkisi de isteğe bağlıdır; yazılmazsa sahne tek renkte ve motifsiz çizilir.

- `colours`: ara bölüm için boncuktaki ve uçtaki renk (`calm`), ana bölümlerin iki rengi buz mavisi (`ice`) ve mor (`violet`); kick ışığının neon renk döngüsü (`flash` renk listesi, döngü `flash_bars` bar sürer ve her bölümde baştan başlar); arka plan ton kayması derecesi (`hue`); bölüme giriş süreleri (`fade` saniye, arka plan için `hue_fade_bars` bar) ve çıkış süresi (`release_bars`). İsteğe bağlı `gap_beats` (varsayılan 3), kaç vuruştan uzun kick arasının bölümü bitireceğini söyler. Bölümler kick'lerden bulunur; bölüm içinde alt motifte boncuktan uca bir buz mavisi–mor gradyan durmadan kayar ve her 8 barda iki uç yer değiştirir. Çizilen semboller aynı gradyanı gözden dışa doğru alır (en yakın sembol boncuktaki, en uzak olan uçtaki renk).
- Katmandaki `tint` (0–1): ton kaymasından ne kadar pay alacağı.
- `looks`: siyah zeminli bir görsel katmanına verilirse katman şarkıyla renk değiştirir: bölümlerde her `every_bars` barda bir sıradaki görünüme `glide_bars` barda geçer, geçerken `dip` oranına kadar solar; kick'siz aralarda `rest` oranında bekler. Her `variants` ögesinde `gamma` (büyüdükçe ince çizgiler seyrelir), `strength`, `fade` (`trunks` noktalarından uzaklaştıkça solma, ölçüsü `reach`) ve isteğe bağlı `stops` (ışığa yeni renkler) bulunur. `keep` elipsleri boyalı haliyle kalır.
- `islands`: görsel katmanındaki ayrı şekiller (ada gibi) tek tek katmana bölünür ve her biri kendi merkezinde, kendi temposunda hareket eder: `rock` (sağa sola yatma, `degrees`), `bob` (inip çıkma, `y`), `swivel` (yatayda daralıp genişleyerek dönme hissi, `amount`); hepsinde `period` saniyedir. `solid` üstü saydamlıkta en az `smallest` piksellik her şekil bir adadır. Birbirine değen şekiller (örneğin şelaleyle bağlı adalar) birlikte hareket eder.
- `morph`: görsel katmanının ikinci hali (`file`, aynı boyutta). Bölümlerde her `every_bars` barda bir `glide_bars` barda ona dönüşür, `hold_bars` bar kalır ve geri döner.
- `effects.eyes`: iki gözün merkezi (`at`) ve yarıçapı (`radius`), katman pikseliyle. Kick'siz aralarda `rest` parlaklığında (0 sönük), bölümlerde boyandığı gibi, katman ikinci haline dönünce `flare` (1'den büyük) kadar parlar.
- `effects.shimmer`: `below_y` altındaki suda akan ışık pırıltıları (`amount`); hiçbir şey yer değiştirmez, yalnız parlaklık oynar. Su turkuaz kabul edilir; beyaz şelaleler için `pale: true`.
- `titles.shadow`: yazıların çevresine yumuşak koyu gölge (0–1); parlak boyanın önünde okunsun diye.
- `effects.turns`: ana bölümlerde iki parça nöbetleşe parlar: katman her `every_bars` barda `gains` değerleri arasında `fade_bars` barda geçer; `part: "water"` yalnız parlak suyu etkiler (`shimmer.below_y` altında).
- `effects.flow`: `tip` noktasından dışa doğru akan ışık; her kick yeni bir ışık dalgası yollar, öncekiler yoluna devam eder (`amount`). Hiçbir şey yer değiştirmez.
- `effects.planets`: katmandaki gezegenler (`at`, `radius` katman pikseliyle, `period` bir tur saniyesi; en çok 4). Boyalı ışık yerinde kalır, yüzey küre üzerinde döner.
- `effects.draw`: ışıklı damar görseli, `tip` noktasından başlayıp damarlar boyunca tek tek çiziliyormuş gibi açılır; her ana bölüm girişinde ve `every_bars` barda bir, `draw_bars` bar sürer. Öncesindeki barda çizilmemiş hali `faint` parlaklığına iner; bölüm içindeki tekrarlarda, verilmişse, yalnız `faint_repeat` parlaklığına iner.
- `effects.draw.opening` (`seconds`, `faint`): video açılırken bir kez hızlı çizim. `effects.draw.entry` (`bars`, `faint`): ilk girişteki ve uzun aradan dönüşteki çizimin kendi süresi ve solukluğu.
- `effects.flow.colour`: akan ışığın parlak yerlere kattığı renk (verilmezse mavi-beyaz).
- `effects.power`: katman şarkının güç eğrisini izler (açılışta ve girişlerde tam güç, uzun arada sönük; [ayrıntı](notlar/guc-egrisi.md)). `gain`, `flow`, `shimmer`: `[sönükte, tam güçte]` çarpanları (olağan bölümde 1). `glow`: güçlü anlarda ışığın çevresine taşan hale. Tam güçte ayrıca aynı katmanın `turns` değeri en yükseğe çıkar, gözler parlar, ikinci hali (`morph`) görünür, renk döngüsü solmaz. Boş `{}` yalnız bunları açar.
- Uçan katman (`kind: "flyer"`): `poses` yalnız ilk N kanat pozunu tutar (kanat yukarıdan düze), `inbetween` her iki poz arasına o kadar ara poz çizer (optik akışla, `assets.inbetweens`); kanat bu pozlar arasında yumuşakça akar. Tengri kartalı 3 poz + 8 ara poz kullanır; dördüncü (kanat aşağı) pozdan ara poz çıkmıyor, bulanıklaşıyor.
- `motif`: boncuktan dışa doğru en çok 5 motif (`ram_horn`, `eye`, `tree`, `wolf_mouth`). `colours` gerektirir. Başlığı aşağıda duran kapaklarda `motif_height` (örn. 0.7) bandı basıklaştırır.
- `titles.boxes` içinde kutu yerine daire de yazılabilir: `{"circle": [x, y, yarıçap]}`.

## Testler

```powershell
python -m unittest discover -s visualizer/tests -t . -v
```
