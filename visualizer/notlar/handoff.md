# Devir notu (2026-12-05)

Yeni oturum buradan başlar. Ayrıntılı geçmiş: [durum.md](durum.md). Süreç: [seri-otomasyonu.md](seri-otomasyonu.md).

## Sıradaki oturum (2026-12-14)

Özel hareket animasyonları: hazır istem [oturum-istemi-hareket.md](oturum-istemi-hareket.md). Aşağıdaki 5 Aralık notları eskidir; güncel durum istemin "Where things stand" kısmında ve [durum.md](durum.md)'de.

## Nerede kaldık

- Dal `feat/tengri-visualizer`, son commit `9e8bf3b` (Albastı sembolleri kaldırıldı). Push edilmedi.
- Türk serisinin 13 tanrısının hepsinin sahnesi var (`visualizer/scenes/*.json`).
- **Tam video hazır (9):** Tengri, Kayra Han, Ülgen, Kuyaş, Erlik, Umay, Ay Ata, Yel Ana, Tulpar (`visualizer/out/<tanrı>/<tanrı>_full.mp4`).
- **Bitmiş WAV bekleyenler (4):** tam render **alma**, kullanıcı WAV'ı verince al.
  - Mergen: bitmiş WAV yok (şimdilik ham Suno çıktısı). Gelince kareler, önizleme, tam video.
  - Asena: 4:00–4:20 civarındaki vokalli kısım çıkarılacak; final WAV gelince tam video.
  - Kızağan: kendi WAV'ı yok; kareler/önizleme Albastı remix taslağıyla alındı. Gelince kareler, önizleme, tam video.
  - Albastı: son mix hazır değil (şimdilik `MYTHOS - 12. ALBASTI - remix.wav`). Gelince tam video.
- WAV klasörü: `D:/Titled Projekts/ab-Youtuber/MYTHOLOGY/Turkish Mythology/` (taslaklar `0.Claude Prompt outs/` altında).
- **Yunan cildi (2026-12-05/06):** Zeus'un **tam videosu alındı** (`visualizer/out/zeus/zeus_full.mp4`, 3:40, `zeus_wrath.wav` ile). Poseidon'un sahnesi ilk tur ayarlı, parçası yok. Plan, kadro, gürlüğe bağlı hale (dönüş hızı, renk, parlaklık), yıldırım hizası ve Suno promptları: [yunan-cildi.md](yunan-cildi.md), [yunan-suno.md](yunan-suno.md), [yunan-suno-denemeler.md](yunan-suno-denemeler.md). Zeus'ta kalanlar: hale dönüşü yeterince hızlı mı (fast_turn 5 sn), video kalitesi (telefon kopyası 900 kbps), 88 sn civarı tepe parlaklığı. Kapak `art/kapaklar/yunan/1.Zeus.png`.

## Dosya düzeni (2026-12-05)

- `art/katmanlar/<tanrı>/`: sahnelerin kullandığı katmanlar (dokunulmaz, hepsi yerinde).
- `art/kaynak/<tanrı>/`: GPT'den indirilen ham dosyalar (eski adıyla `Downloads/`daki `alb-*`, `asena-*`, `kizagan-*`, `poseidon-*`, `zeus-*`, `yunan-*`). `art/kaynak/turk-gpt/`: Türk serisinin GPT'nin kendi adlandırdığı çıktıları (1–2 Aralık). `art/kaynak/yunan-kapak/`: 5 Aralık ChatGPT görselleri. Yeni indirmeler de iş bitince buraya taşınır.
- Yunan müzikleri: `D:/Titled Projekts/ab-Youtuber/MYTHOLOGY/Greek Mythology/` (Zeus taslakları ve `Zeus' Wrath.mp3`).
- `visualizer/out/<tanrı>/`: tam videosu olanlarda yalnız `<tanrı>_full.mp4`; süren işlerde son üç kare ve son önizleme. Denemeler ve eski sürümler Geri Dönüşüm Kutusu'na gönderildi (77 dosya, 611 MB). Yeni deneme görselleri scratchpad'e yazılır, `out/`a değil.

## Kurallar (kullanıcı kararları)

- Türkçe, kısa cevap; kullanıcı sesle yazıyor.
- Commit yalnız istenince; push asla; commit/PR'da attribution satırı yok.
- `index.html`, `style.css`, `script.js` dokunulmaz. `art/` takip dışı; çıktılar `visualizer/out/<tanrı>/`.
- Kalıcı silme açık onay ister; yoksa Geri Dönüşüm Kutusu.
- Kurulum onaysız yok; ajan, istenmedikçe açılmaz.
- Yeni test yazılmaz ama her değişiklikten sonra `python -m unittest discover -s visualizer/tests -t .` (320 test) çalıştırılır.
- Boyalı resmi bükme/dalgalandırma efekti yok. Figürde kick/bas/nefes atışı yok (`kick_glow` 0); güç kazancı olur.
- Şimşek/çizim uçları tanrının arka plan rengini alır.
- Başlık katmanı "MYTHOS TRANCE" + tanrı adı, tanrılar arasında tutarlı (Türk cildi). Yunan cildinde tek sabit başlık, tanrı adı yok: `art/katmanlar/yunan-ortak/baslik.png`.
- İş akışı: önce üç kare (sönük, orta, en parlak), sonra kısa önizleme, onaydan sonra tam render.
- Telefona gönderim 30 MB sınırlı: 720p kopya (`scale=1280:720`, libx264 3000k, aac 128k; ffmpeg `imageio_ffmpeg`'den).

## GPT görsel akışı

- Her cildin kendi ChatGPT sohbeti var (Claude in Chrome ile). Türk: https://chatgpt.com/c/6b1034a4-cd78-83eb-a36c-e4771bf0db47 · Yunan: https://chatgpt.com/c/6b13ea00-0528-83eb-80b9-3341ac3d075a "Claim offer"a tıklanmaz.
- Ekran görüntüsü zaman aşımına uğruyor; her şey JS ile: `window.ask(t)` (contenteditable'a `insertText`, sonra `button[aria-label="Send"]`), ~95 sn bekle, `window.dl(ad)` (son `img[alt^="Generated image"]` blob'unu İndirilenler'e kaydeder). Sayfa yenilenince ikisi yeniden tanımlanır.
- Kapak `file_upload` ile "Attach photos" girişine eklenir; yalnız depo içindeki dosyalar yüklenebilir. Bir batch'te tek katman.
- Sonra: `python -m visualizer.series intake <tanrı> --from C:/Users/4D/Downloads --map "06-x.png=indirilen.png"`.
- El/parmak bozuksa: figürün kendisini gönderip yalnız eli düzelttirmek işe yaradı (Albastı).

## Komutlar

```
PYTHONIOENCODING=utf-8 python -m visualizer.render still   --scene visualizer/scenes/<t>.json --audio "<wav>" --at <s> --out visualizer/out/<t>/<t>_still_<ad>.png
PYTHONIOENCODING=utf-8 python -m visualizer.render preview --scene ... --audio ... --start <s> --seconds 45 --out visualizer/out/<t>/<t>_preview.mp4
PYTHONIOENCODING=utf-8 python -m visualizer.render full    --scene ... --audio ...
```

Kare zamanları: `ColourClock(analyze_file(W), sc['colours']).sections` ve `PowerClock(...).at(t)` ile en düşük, en yüksek ve ~0,65 güç anı.
