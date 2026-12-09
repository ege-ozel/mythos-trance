# Poseidon: yeni oturum istemi (2026-12-09)

Aşağıdaki metni yeni oturumun ilk mesajı olarak yapıştır.

---

Poseidon sahnesine (visualizer/scenes/poseidon.json) güç hissi veren 9 maddeyi ekliyoruz. Önce CLAUDE.md'yi, visualizer/notlar/yunan-cildi.md'yi ve visualizer/notlar/handoff.md'yi oku.

**Durum (önceki oturumdan):**
- Poseidon sahnesi Zeus seviyesine yaklaştırıldı: arka plan kısıldı (power gain/glow), halo Zeus gibi konumlandı (hale-cember + hale-cember-cakma, merkez 832,537; pivot 830,426.5), halo renkleri şimşek `looks` döngüsünde, açılış çizimleri, başlık Zeus ile aynı (tint 0, hue 0, gain 0.95).
- Yeni katmanlar: kopuk, deniz-catlak, deniz-catlak-sutun, mercan-parilti, mercan-islak, gok-parilti (+b), dalga-parilti, bulutlar, trident-simsek (+cakma), trident-el (el + asa + üçlü mızrak ayrı katman). Kodla çıkarılanlar visualizer/notlar/poseidon_katman.py içinde.
- Zirve ışığı katmanları (trident-simsek-cakma, hale-cember-cakma) `power.peak` ile; üçlü mızrak ışığı ve spiral, elin etrafında yumuşakça (smoothstep, 55 px) sönüyor, el kesiyor.
- Zirve beyazlığı: 3:45 karesinde blown (>250) ≈ %5.8–8.9 (hedef ≤ %5).
- Zirvedeki ada tepesi tapınağı GPT ile Sounion tarzı Dor tapınağına değiştirildi (yalnız video katmanı 03-ada.png). **Kapak 2.Poseidon.png hâlâ eski tapınakta**: güncellenmedi (karar bekliyor).
- Mercanlar ve denizatları GPT ile yeniden çizildi (kaya tabanlı mercan, bronz denizatı), 05b-mercan.png. Kontak gölgesi 05-poseidon-kuru.png'ye pişirildi.
- Kullanılmayan eski figür art/kaynak/poseidon/05-poseidon-eski-figur.png'ye taşındı. Laurel halka (poseidon-hale-defne.png) sahnede kullanılmıyor, bilinçli.
- Yedekler geçici scratchpad'de (yedek/) olabilir; kalıcı değil. Önemli bir değişiklik öncesi art/katmanlar/poseidon/ dosyalarını kopyala.

**Girdiler:**
- Parça: `C:\Users\4D\Downloads\Poseidon.wav` (Zeus: `D:\Titled Projekts\ab-Youtuber\MYTHOLOGY\Greek Mythology\Zeus' Wrath.mp3`). Başka dosya için kör arama yapma, bana sor.
- ChatGPT katman sohbeti (Claude in Chrome ile): https://chatgpt.com/c/6b17ff02-31d8-83ea-9e8d-98cef84fb6c0 ("Katman Görseli Oluşturma"). Eski Yunan cildi sohbeti açılmıyor. İngilizce istem sorun değil. Kapak: art/kapaklar/yunan/2.Poseidon.png. Görsel indirme: sayfada JS ile fetch + `a.download`, dosya Downloads'a düşer, oradan art/kaynak/poseidon/'a taşı.
- Ön izleme: `python -m visualizer.render preview --scene visualizer/scenes/poseidon.json --audio <wav> --start N --seconds 20 --out visualizer/out/poseidon/<ad>.mp4`; sakin = 0–20 sn, yüksek = 215–235 sn. Telefon kopyası: ffmpeg (imageio_ffmpeg), `scale=1280:720 -b:v 900k`. Eski önizlemeleri sil, oynatıcıda açık dosya `_2` adıyla kayıt olur.

**Yapılacak 9 madde (sıra önerisi: 1–4 önce):**
1. Dalga tepelerindeki köpük atları ayrı katman yap (kapaktaki iki beyaz at başı), zirvede parlasın ve hafif yükselsin (çarpıtma yok).
2. Kademeli üçlü mızrak boşalması: Zeus'taki simsek-faz1–4 / simsek-on-faz1–4 mantığı, figürün önünde ve arkasında, teal/mavi/mor `looks`; 2–3 yeni GPT görseli.
3. Figürde akan su (islak/akinti benzeri, ritimle akan sızıntılar), ışık katmanı, figüre nabız yok.
4. Gözlerde ışık: Athena'daki 03b-goz gibi cyan göz parıltısı, yalnız ışık katmanı (karakter nabzı yok kuralına uy).
5. Sağ taraf için ikinci bulut katmanı (Zeus'taki bulutlar-sag gibi).
6. Düşen serpinti ve sis katmanı (adanın önünde).
7. Halodan çıkan ışık hüzmeleri.
8. Alt süs bandının arkasında yavaş dönen girdap.
9. Üçlü mızrakta en yüksek vuruşlarda şok dalgası halkası (engine ring ayarları Greek sahnelerinde kapalı; önce nasıl göründüğünü dene).

**Kurallar:** opaklık parlaklık değildir (kıs/parlat: gain/glow); çarpıtma yok; figürde kick/bas/nefes nabzı yok; yeni test yazma (mevcut seti çalıştır: `python -m unittest discover -s visualizer/tests -t .`); sahne incelemesinden önce `python visualizer/notlar/kalite_kontrol.py visualizer/scenes/poseidon.json --still <kare.png>` çalıştır ve çıktısını, birkaç kareyi ve değişiklik özetini Opus inceleme ajanına ver (video editörü/kompozitör persona, salt okuma). Zirve karesinde (3:45) blown ≤ %5 hedefle. Bittikten sonra sakin ve yüksek ön izleme + telefon kopyası üret ve bana gönder (SendUserFile).

**Açık sorular (benden sor):** kapak 2.Poseidon.png yeni Sounion tapınağıyla güncellensin mi; mercan taban kayaları throne kayasına daha çok karıştırılsın mı.
