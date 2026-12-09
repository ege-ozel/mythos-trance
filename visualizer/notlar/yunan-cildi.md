# Yunan cildi: Rise of the Gods (başlangıç 2026-12-05)

Plan: "Gemini Görsel MYTHOS TRANCE" sohbeti. Görsel ve süsleme istekleri için Yunan cildinin kendi GPT sohbeti var: https://chatgpt.com/c/6b13ea00-0528-83eb-80b9-3341ac3d075a ("Yunan Süsleme Önerileri").

Kapaklar: `art/kapaklar/yunan/1.Zeus.png` ve `0.Titanlar-poster.png` (Titanlar ayrı ve sonraki bir albüm).

Kadro (renkler öneri): Zeus beyaz altın · Poseidon okyanus mavisi · Hades siyah-mor · Hera zümrüt-altın · Athena safir-gümüş · Apollon güneş altını · Artemis ay gümüşü · Ares kan kırmızısı · Aphrodite pembe altın · Hermes turkuaz · Hephaistos lav-bakır · Demeter zeytin yeşili · Dionysos ametist-bordo.

## Başlık: cilt boyunca sabit (kullanıcı kararı, 2026-12-05)

Yunan cildinin bütün videolarında aynı başlık ve süsler kullanılır, bir daha istenmez. `art/katmanlar/yunan-ortak/`:
- `baslik.png`: "MYTHOS TRANCE" (tanrı adı yok; Türk cildindeki "MYTHOS TRANCE + tanrı adı" kuralı bu ciltte geçerli değil).
- `ornament-tepe.png`: başlığın iki yanında meander bandı, defne dalı ve palmet. GPT'nin hâli M ve E harflerine biniyordu; her yarı dış ucundan sabit tutularak 0,834 kat küçültüldü (iç uçlar x 412 ve 1259, başlık 427–1243). GPT'nin ilk hâli `Downloads/yunan-ornament-tepe.png`.
- `ornament-alt.png`: altta meander frizi, ortada defne çelengi içinde güneş yıldızı.

İlk süs (kapaktaki kıvrımlı filigran) Türk cildine fazla benzediği için atıldı. Süs isteklerinde referans olarak kapak değil, kendi katmanlarımızdan birleştirilen `art/kapaklar/yunan/zeus-ref-yeni.png` verildi.

## Şimşek çözümü (Zeus)

- `zeus-06-zeus-simseksiz.png`: GPT'ye Zeus katmanı verilip yalnız şimşek sildirildi; yumruk aynı yerde kaldı (ilk katmanla örtüşme %96).
- Elindeki şimşek ilk Zeus katmanından kodla ayrıldı (mavi pikseller + iki figür arasındaki fark, gözler hariç). Yumruğun **arkasına** konunca tutuyor gibi duruyor. Beyaz ortası eksik çıkabilir; ayırma eşiği düzeltilecek.
- `zeus-05-simsek-kollari.png`: eldeki şimşekten yayılan ince kollar, ana şimşek yok. **Yerine geçti:** `zeus-05-simsek-yeni.png` (ana şimşek + kollar, kapaktaki gibi beyaz çekirdek ve lavanta ışık; referans olarak şimşekli Zeus katmanı + kapak verildi). Şimşeksiz Zeus'un arkasına, 18 px sola kaydırılarak konur (sahnede `offset`). Kodla ayırma ve hizalama denemeleri bırakıldı. Yumruğun altındaki ana şimşek parçası (y > 325) ayrı bir katman olarak Zeus'un **önüne** konur; kapakta da şimşek kolun önünden iner. Tamamı arkada kalınca şimşek elden çıkmıyor, kolun arkasından geçiyor gibi görünüyordu. Kullanıcının seçtiği ayar: öndeki parça arkadakine göre 12 px sağda ve 10 px aşağıda (ham görsele göre x −6, y +10). Böylece yumruğun altındaki el boşluğu kapanıyor. Alt ana şimşek yalnız öndeki katmanda; arkadakinden silindi, yoksa kolun solunda ikinci bir şimşek görünüyor. Ayırma: parlaklık > 150, 7 px açma, 300 px'ten büyük parçalar, y > 325, 25 px genişletme, 31 px yumuşatma. Deneme: `visualizer/out/zeus/zeus_deneme_yumruk_on.png`, karşılaştırma `zeus_deneme_kaydirma_0_12_24.png`.
- İki renk ve soluk hâl motorda renklendirme ve solma ile yapılacak, ayrı görsel yok.

## Zeus katmanları (2026-12-05)

Kapaktaki yan tanrılar (Poseidon, Athena, Hades, Apollon, Artemis) videoda yok; kullanıcı Zeus'u tek başına istedi. `tanrilar` katmanı tanrı dosyasından çıkarıldı. Sütunlar ilk denemede çok küçük geldi; boyut yüzdeyle yazılınca düzeldi. İndirilenler (`Downloads/`): `zeus-01-gok`, `02-manzara`, `03-bulutlar`, `04-hale`, `05-simsek-kollari`, `06-zeus-simseksiz`, `07-sutunlar`. Kullanılmayacaklar: `zeus-04-tanrilar`, `zeus-05-simsekler` (ana şimşek yanlış yerde), `zeus-06-zeus` (yalnız şimşeği ayırmak için), `zeus-08-baslik` ve `zeus-09-ornament` (ortak klasöre alındı veya atıldı). Sırada: tanrı dosyasını bu katmanlara göre güncellemek, sonra `intake`.

## Zeus: depoda (2026-12-05)

11 katman `art/katmanlar/zeus/` altında: gok, manzara, bulutlar, hale, simsek, zeus, simsek-on, sutunlar, baslik, ornament-tepe, ornament-alt. Şimşek dosyaları `visualizer/notlar/zeus/simsek_ayir.py` ile üretildi; ortak üç katman `yunan-ortak/` klasöründen kopyalandı. İlk sahne ayarı `visualizer/scenes/zeus.json` (henüz ayarlanmadı); katman kontrolü `visualizer/out/zeus/layers_check.png`: hepsinin zemini temiz ayıklanıyor. Kare ve önizleme için bitmiş Zeus WAV'ı bekleniyor.

## Poseidon (başlangıç 2026-12-05)

Kapak GPT'ye ürettirildi (kullanıcı kararı): referans `zeus-ref-yeni.png`, Poseidon tek başına Zeus'un yerinde ve boyutunda, tahtta, elinde altın trident; arkada hale, kıvrılan dev dalga, batık tapınak; önde iki sütun; okyanus mavisi-turkuaz ve altın; ruh hâli güç ve korku; üstte ve altta başlık/friz için boş şerit; yazı yok. Sonuç: `art/kapaklar/yunan/2.Poseidon.png` (1672×941).

## GPT'nin süsleme önerisi (henüz onaylanmadı)

Kullanıcı kararı (2026-12-05): kodla çizilen şerit ve motifler görsellere genelde iyi oturmuyor. Önce Zeus'un katman görselleri alınacak, süslemeler onlara bakarak sonra düşünülecek.

| Türk cildi (kodla çizilen) | Yunan karşılığı |
|---|---|
| Alt kilim şeridi (kick'te neon) | Meander şeridi: meander · tanrı mührü · aynalanmış meander. Yedek motifler: dalga (Poseidon), anthemion/palmet, defne |
| Gökte dönen madalyonlar | Mühürler: defne çelengi, güneş rozeti, meander çemberi, İyon volütü, sekiz köşeli yıldız, palmet. İçlerinde tanrının üç sembolü |
| Göktürk harfleri | Yunan büyük harfleri; ya tek tek süzülen harfler ya da madalyon çevresine dairesel yazıt |
| (yeni) | Yanlarda Dor sütunu, tapınak alınlığı, triglif-metop frizi; yalnız altın kontur |

Zeus için önerilenler: madalyonlarda şimşek, kartal ve göksel rozet; merkez mühür olarak şimşek ve meşe çelengi; yazıt ΖΕΥΣ · ΚΕΡΑΥΝΟΣ · ΟΛΥΜΠΟΣ; kick ışığı elektrik mavisi (#348CFF); altın tonu #DDB35A.

Motorda karşılığı: `visualizer/motif.py` (şerit motifleri), `visualizer/symbols.py` (madalyonlar, `_STROKES` harfleri). Yunan motifleri ve harfleri buraya yeni çizim olarak eklenir.

## Poseidon: depoda (2026-12-05)

9 katman `art/katmanlar/poseidon/` altında: gok, dalga, ada, hale, poseidon, sutunlar ve ortak üç katman. Katman kontrolü temiz (`visualizer/out/poseidon/layers_check.png`). Dalganın kıvrımının içi boş kalıyor, sorun değil. Ada kapaktakinden büyük, sahnede küçültülebilir. Sahne taslağı `visualizer/scenes/poseidon.json`, henüz ayarlanmadı.

## Zeus sahnesi ve önizleme (2026-12-05)

Parça: `Downloads/Zeus' Wrath.mp3` (3:40). Kullanıcının istekleri: şimşek başta elde oluşsun ve kalsın, ara ara çatırdasın, bütün katmanlar Erlik'teki gibi sağa sola oynasın.
- Şimşek: `simsek` ve `simsek-on` bir kez çizilip kalıyor (`only_opening`, 2 sn sonra 4 barda; uç yumrukta, [556, 318]). Kopyaları (`-cakma`) her 8 barda bir barda yeniden çiziliyor; çatırtı bu. Uç renkleri lavanta, mavi ve beyaz. Hepsi Zeus'u takip ediyor.
- Hareket: gök 2° salınım; manzara, bulutlar, Zeus (x 8 px) ve sütunlar kayıyor; nefes atışı yok.
- Alt süs `normal` karışım ve gölgeyle; ekran karışımında madalyon beyaz cübbede kayboluyordu. Her 16 barda bir madalyondan çiziliyor.
- Türk cildinden kalan semboller ve alttaki motif şeridi kaldırıldı, `kick_glow` 0.
- Kareler `visualizer/out/zeus/zeus_still_{olusum,sonuk,orta,parlak}.png`; önizleme `zeus_preview.mp4` (0–45 sn) ve 720p kopyası.

## Süsler yenilendi (2026-12-05, kullanıcı isteği)

- Alt ortadaki 16 ışınlı yıldız Vergina Güneşi'ydi: Makedon kraliyet amblemi, panteonla ilgisi yok, siyasi olarak hassas. GPT'nin önerisi ve seçim: defne çelengi içinde **sekiz yapraklı rozet**. Diğer öneriler: phiale (sunu kâsesi), Dor tapınak alınlığı.
- Üst uçlar: defne dalı ve küçük palmet kalktı; yerine **çift İyon volütü üstünde yedi yapraklı palmet akroter** geldi (iç uçlar x 413 ve 1258, başlık 427–1243).
- Kullanıcı: bant ile orta parça arasında geçiş sertti. İkisinde de bandın rayları volüte kıvrılıp orta parçaya akıyor; altta defne dalı bant boyunca incelerek uzanıyor.
- Dosyalar: `Downloads/yunan-ornament-{tepe,alt}-v3.png` → `yunan-ortak/`, Zeus ve Poseidon katmanları. Eskileri Geri Dönüşüm Kutusu'nda. Kesit referansları `art/kapaklar/yunan/ref/`.
- Alt süs artık düz uzaklığa göre (`draw.straight`) ortadan iki yana simetrik çiziliyor; eskiden soldaki üst çizgi geç geliyordu. Motora eklenen seçenek: `draw.straight` (`veins.drawing_order(straight_only=True)`); öndeki şimşek de bununla delik bırakmadan doluyor.
- Zeus tam videosu bitmiş müzik bekliyor (kullanıcı: "cebe koyalım").

## Süsler: son hâl (2026-12-05)

- Üst: palmetler kaldırıldı (kullanıcı: oyuncak gibi). Bandın ucundaki volüt GPT'ye 4–5 turlu, psikedelik bir altın spirale büyütüldü (`Downloads/yunan-ornament-tepe-spiral.png`); her yarı dış ucundan sabit 0,88 kat küçültülüp aynalandı (iç uçlar x 410 ve 1261, y 19–134).
- Alt: orta parça genişletildi (genişliğin ~%43'ü), sol yarı aynalanarak tam simetrik (`Downloads/yunan-ornament-alt-v4.png`).
- Simetri ve küçültme: `visualizer/notlar/araclar/yunan_sus_simetri.py`. Ara hâller Geri Dönüşüm Kutusu'nda; kesit referansları `art/kapaklar/yunan/ref/`.

## Başlık ve alt labirent (2026-12-05)

- Başlıktaki tapınak çatısı kaldırıldı (kullanıcı seçimi; dağın tepesindeki tapınak kaldı, o Olimpos'u gösteriyor). Kelimeler arası boşluk kapatıldı (MYTHOS +32 px, TRANCE −30 px), başlık 25 px aşağı indi: y 36–104, Türk cildindeki başlıklarla (üst kelime y ~21–28'den başlıyor) ve Zeus kapağıyla aynı hizada. Üst spiraller de 25 px indi.
- Alt süs: "psikedelik labirent". Ortada Knossos sikkelerindeki yedi turlu Girit labirenti, iki yanda labirentten çıkıp düz meander bantlarına akan kıvrımlı yollar (`Downloads/yunan-ornament-alt-labirent.png`, aynalanarak simetrik). Sahnede ışık labirentin merkezinden yollar boyunca dışa çiziliyor (`draw.tip` [836, 845], 8 bar, açılışta 4 sn); görsel simetrik olduğu için `straight` gerekmedi.

## Spiral düzeltmesi, şimşek açılışı (2026-12-05)

- Üst spiral: iç turdaki meander deseni birden düz çizgiye dönüyor, dış turun başında sıkışıyordu. GPT'ye tek parça, deseni eşit aralıklı ve merkeze doğru incelen bant olarak düzelttirildi (`Downloads/yunan-ornament-tepe-spiral-v2.png`), sonra küçültülüp aynalandı ve 25 px indirildi.
- Şimşek: açılışta eldeki şimşek çizilmeden önce soluk (`opening.faint` 0,3) duruyor; çizim 3. saniyede başlıyor. Videonun ilk 6 saniyesinde ışık katmanları zaten sıfırdan yükseliyor (`power._RISE`), o yüzden ilk 1–2 saniyede el hâlâ boş görünür. En yüksek parlaklık %5 düşük (gain 1,5 → 1,425; çatırtı 1,4 → 1,33).
- Zeus'un deri çatlakları (pazı, ön omuz, göğüs, serratus) göz rengiyle parlasın isteği: kodla ayırma kas gölgelerini ve saçı da yakaladı; GPT'nin ayrı çizdiği çatlaklar figürle hizalı değil (`Downloads/zeus-catlaklar.png`, kullanılmaz). Sıradaki yol: GPT'ye aynı Zeus'u çatlakları mavi parlarken çizdirmek, figürü bizimkine hizalayıp farkı almak. Göz rengi: RGB ~(77, 141, 203), en parlak (211, 252, 252).
- **Çatlaklar yapıldı:** GPT'ye aynı Zeus figürü verilip yalnız deri çatlakları göz rengiyle parlatıldı (`Downloads/zeus-catlak-parlak.png`, fark ortalaması 5/255). `visualizer/notlar/zeus/catlak_ayir.py`: ECC ile hizalar, bizim figürden belirgin biçimde mavileşen yerlerde GPT'nin kendi parlak çizgilerini (tophat) alır, göz renginde ince çekirdek ve mavi ışıkla siyah zeminli katman yapar → `art/katmanlar/zeus/12-catlak.png`. Sahnede Zeus'un hemen üstünde, Zeus'u takip ediyor. Her çatırtıda (8 bar) ışık yumruktan kola ve göğse 2 barda akıyor, arada %25 soluk; ilk çizim 6. saniyede.

## Zeus: şimşek rengi, açılış sönmesi, bulutlar (2026-12-05)

- Şimşek artık baştan çizilmiyor (kullanıcı). Açılışta bir kez sönüp yeniden parlıyor: `fades` her 1000 barda bir (yani bir kez), `offset_bars` −994 ile ilk sesten 2 bar sonra; 1 barda söner, 1 bar karanlık, 2 barda geri gelir (~3,8–10 sn). Sönükken %35 kalıyor (`fades.low`, motora eklendi: `render._faded`), el boş kalmasın diye (kullanıcı). Çatırtı kopyaları da aynı sönmeyi alıyor; yoksa aralarda bütün şimşeği gösteriyorlar.
- Renk değişimi: dört şimşek katmanında `looks`, her 8 barda bir sırayla kendi lavantası, elektrik mavisi ve mor-pembe (1 barda geçiş).
- Çatlaklar abartıldı: ışık 4,5 px yayılıp 2,2 kat; güç [0,5, 1,8], parıltı 0,7, sakin hâl %45.
- Sağdaki bulutlar ekran karışımında soluk ve saydam görünüyordu. `03-bulutlar-sag.png`: bulut katmanının sağ yanı (x 1080'den 1280'e yumuşak geçiş) yeşil zeminde opak; `normal` karışımla `bulutlar`ın üstünde, onu takip ediyor. Sol yan eskisi gibi saydam kaldı.

## Zeus: şimşek bir kez oluşur, kollar sonra (2026-12-05, kullanıcı)

- `05-simsek.png` ikiye ayrıldı: ana şimşek (parlak çekirdek > 300 px + uçları, 61 px genişletilmiş) ve `05-simsek-kollar.png` (gökteki ince kollar). Eski `05-simsek.png` Geri Dönüşüm Kutusu'nda; `simsek_ayir.py` ile yeniden üretilebilir.
- Ana şimşek (arka ve ön) 1. saniyede yumruktan düz uzaklıkla (`straight`) 4 barda oluşur, bir daha sönmez (`fades` kaldırıldı). Kollar 12. saniyede başlayıp 8 barda damarları boyunca yavaşça çizilir. Çatırtı kopyaları kendi parçalarının açılışından sonra başlar.
- Sırada (kullanıcı fikri): GPT'den şimşeğin daha sakin bir hâli; varsayılan o olsun, şimdiki hâl en parlak an olsun.

## Zeus parlaklık kısma (2026-12-05)

- Kullanıcı: en parlak an "bakılamayacak gibi". Tüm `power` gain hi ×0.87 ve glow ×0.87; sonra hi ×0.94 (çakma kopyalar ×0.82); son olarak çakma dışı hi ×0.96; kullanıcı "biraz daha kıs" deyince hepsi hi ve glow ×0.95.
- Ölçüm (88 sn karesi, gri ortalama): 132.2 → 114.2 (−%13.6); patlamış piksel (>250) %4.3 → %2.9.
- Nesnel ölçüt önerisi: en parlak karede ortalama luma ≤ ~120/255, patlamış piksel ≤ ~%3. Algı yine göreli (telefon parlaklığı, karanlık oda, YouTube karanlık mod).

## Zeus sakin ön şimşek (2026-12-05)

- Ön şimşek (`07-simsek-on.png`) geniş beyaz çekirdeğiyle kolu saydam gösteriyordu. Opak yapmak (normal blend + pus kesme) düz beyaz levha verdi, geri alındı.
- GPT'den aynı şekilde sakin, kalınca sürüm alındı: `07-simsek-on-sakin.png` (ham: `art/kaynak/zeus/zeus-simsek-on-sakin-kalin.png`; ilk ince sürüm `zeus-simsek-on-sakin.png`). `simsek-on` artık bunu kullanıyor.
- Parlak sürüm `simsek-on-cakma`da kaldı; yeni `power.peak: true` ile yalnız en yüksek güçte görünür (kazanç × `halo(level)`, motor `engine.py` `_empower`).
- Açılış: `simsek-on-acilis` (parlak resim) sakin şimşekle birlikte çizilir, ~9 sn'den sonra 3 barda söner ve bir daha gelmez (`fades`: every_bars 10000, offset 5, out 3). Sonrası sakin varsayılan; parlak yalnız `peak` anlarında.
- Hale: `normal` blend + yeni `power.appear` (opaklık `presence` ile sıfırdan yükselir, sonra tam opak); parlaklık gain [0.5, 0.85]. Ekran blend'de arkası görünüyor, saydam duruyordu.
- Üst şimşek (yumruk üstü, `05-simsek`) de sakinleştirildi: GPT'den ince (`05-simsek-sakin-ince.png`) ve orta (`05-simsek-sakin-orta.png`) üst parça; ilk denemede içi boş kontur ve fazla uzun geldi, düzeltildi. Orta, ince sürümün şekil referansıyla istendi, ikisi aynı yolu izliyor. Alt ince: `07-simsek-on-sakin-ince.png`.
- Şu an varsayılan orta set (`simsek` + `simsek-on`); parlak eski parçalar `*-acilis` (açılışta bir kez) ve `*-cakma` (`peak`).
- Kullanıcının sonraki fikri (2026-12-05): şimşek enerjiye göre fazlarda gezsin: ince, orta, varsayılan, çok enerjili yerlerde kısa süre en parlak (4. faz) ve geri düşüş. En parlak anlar düşükten yükseğe geçişlerde ve en yüksek enerjili yerlerde. Kullanıcı Youlean Loudness Meter ile LUFS çıktısı verebilir.
- Şimşek fazları (kullanıcı, 2026-12-05): 0 = oluşum (ince set `*-olusum`, 1,0–1,5 sn çizilir, 1,7 sn'den 1 sn'de orta sete geçer); 1 = orta kalın sakin, sönük, en uzun görünen; 2 = orta parlaklık, orta-yüksek enerji; 3 = aşırı parlak (eski resim, `*-cakma`), yalnız patlama anları ve düşükten yükseğe geçişler; en kısa süre. 1↔2 git-gel olacak. Şimdilik 1/2 ayrımı güç kazancıyla (gain lo 0.6), 3 `peak` + `appear` (intro'da 5,7 bara kadar gizli; güç saati açılışta 6 sn'de tam güce çıktığı için). LUFS'a göre trafik sonra.
- Başlık `normal` blend: harfler şimşeğin önünde, şimşek harflerin içinden görünmüyor.
- Yeni fazlar (2026-12-05): GPT'den eski parlak şimşeğin aynı şekil ve kalınlıkta sönük (`zeus-simsek-faz1.png`) ve orta (`zeus-simsek-faz2.png`) hâli; referans üst+alt birleşimi `simsek-tam-referans.png`. Yumrukta ikiye kesildi (üst y<345 rampası 330–345, alt y≥319 rampası 319–332): `05-simsek-faz{1,2}.png`, `07-simsek-on-faz{1,2}.png`.
- Faz 0 (1,0–1,5 sn): çizim açılırken beş görünüm 0,1 sn arayla geçiş yapar: ince → orta sakin → faz1 → faz2 → faz3 (`simsek[-on]-{ince,orta,faz1,faz2,faz3}`; `appear` + tek seferlik `fades`). Bu katmanlarda `power` yok: gücün 0'dan yükselmesini beklemeden görünürler. Faz 3 2,2 sn'den 0,8 sn'de söner; altında faz 2 kalır ve hiç kaybolmaz. `*-cakma` (eski parlak, `peak`) sonraki patlamalar için duruyor. Faz 1↔2↔3 trafiği LUFS ile sonra.
- Faz 2 alt parça (`07-simsek-on-faz2.png`) 20 px sağa kaydırıldı (kullanıcı onayladı).
- Açılıştaki tüm alt parçalar 20 px sağa kaydırılmış kopyalarla (`*-kay.png`); `simsek-on-cakma` da `07-simsek-on-kay.png` kullanıyor. Faz 2 alt parça `normal` blend: geçiş dışında tam opak, kol içinden görünmüyor.
- Faz 4 (2026-12-06): `zeus-simsek-faz4.png` (Faz 3'ten kod ile, yumuşak bloom; ham: `art/kaynak/zeus/`), `05-simsek-faz4.png` / `07-simsek-on-faz4-kay.png`. Açılış artık altı görünüm: ince → orta → faz1 → faz2 → faz3 → faz4 (1,0–1,5 sn); faz4 2,2 sn'den 0,8 sn'de söner. **Varsayılan faz 3** (`simsek[-on]-faz3`, kalıcı, `looks` ile renk değişimi). Çok düşük enerjide faz 2'ye geçiş LUFS gelince. `*-cakma` (patlama anları) artık faz 4 görselini kullanıyor.

## Poseidon sahnesi (2026-12-06)

- Başlık `normal` blend, kapaktan gelen eski başlık kutuları kaldırıldı (`titles.boxes` boş), alt ornament, `semboller`, `motif` ve aksan çizimleri çıkarıldı.
- Hale iki katman oldu (GPT, tam çember, `art/kaynak/poseidon/`): `04-hale-cember.png` (Yunan anahtarı halkası, arkada, `spin` 90 sn/tur, pivot [831, 426]) ve `04-hale-defne.png` (defne dalları, halkanın önünde, Poseidon'un arkasında). İkisi `normal` blend + `power.appear`, gain [0.5, 0.85].
- Dalga: `drift` y 10/17 sn, x 8/41 sn; `shimmer` 0.55 (parlak cam göbeği suyunda akan parıltı) ve `twinkle` 0.35 (köpük çakmaları). Ada: `shimmer` 0.5 `pale` (şelaleler).
- Gözlenen kusur: dalga ve cüppede yeşil perde sonrası kalan blok parçalar (açık mavi kareler). Katman kaynaklı, düzeltilmedi.
- Zeus halesi de Poseidon gibi iki katman (2026-12-06): `04-hale-cember.png` (GPT'den temiz, tam daire Yunan anahtarı halkası, `art/kaynak/zeus/zeus-hale-cember.png`; ölçek 1,074 ve yeni merkeze (834,5; 376) kaydırıldı, `spin` 90 sn/tur, pivot [834,5; 376]) ve `04-hale-defne.png` (defne çelengi, yıldız ve çapraz saplar, sabit). Eski tek parça hale (`04-hale.png`) yerinde duruyor. Çemberdeki desen: ilk istekte düzenli geldi, sol altta küçük bir bozukluk var; kabul edildi.
- Poseidon halkası GPT'den ikinci kez, düzenli desenle alındı (`poseidon-hale-cember-2.png`; ölçek 1,023, merkeze [830,5; 425,5] oturtuldu). Eski halka: `art/kaynak/poseidon/04-hale-cember-eski.png`.

## Gürlüğe bağlı hale (2026-12-06)

- **Gürlük:** `audio.py` WAV'dan K-ağırlıklı (BS.1770) 3 sn short-term gürlüğü hesaplar (`short_term_loudness`); Zeus'ta Youlean CSV'si (`visualizer/notlar/zeus/zeus.csv`) ile korelasyon 0,96, sabit ~4 LUFS ölçek farkı. `intensity` (0..1) parçanın kendi aralığındadır: alt çeyrek 0, en yüksek %3 ise 1. `heat` intensity'nin toplamıdır (saniye). Zeus'ta Faz 1 ≈ intensity 0, Faz 2 ≈ 0,15–0,6, Faz 3 ≥ 0,6.
- **Dönüş:** `spin` hareketine `fast_turn`: `turn` sakin, `fast_turn` en gürültülü yerdeki tur süresi. Açı hızın toplamından hesaplandığı için sıçramaz. Zeus 54,1 sn (32 bar) ile 13,5 sn (8 bar); Poseidon 60 ile 18.
- **Renk:** `effects.hue`: `[[intensity, derece], ...]`, rengin tonunu döndürür, parlaklığı korur. Zeus: sakin mavi (−190), orta altın (0), zirve mor (−130). Poseidon: derin mavi (−190), zirve turkuaz (−215); `looks.tint` nötr, `solid` siyahı önler.
- **Parlaklık:** `effects.loudness`: `gain` ve `glow` için `[[intensity, değer], ...]`. Bölüm yapısı yerine gürlüğe göre; `power` yalnız `appear` için kaldı (giriş).
- Yapıya bağlı etkiler (çizim, göz, yıldırım zamanı) `power.py` eğrisinde kalır.
- Zeus yıldırımı: `faz2` ve `on-faz2` `blend normal` olduğu için `draw.hollow` açık (siyah leke gitti), dosyaları `-r` (1,9° döndürülmüş); `ince` ve `orta` konumları sahnede (`orta` x 825, y 482).
- Notlarda henüz yok: anahtar onarım betiği, `looks.solid`/`tint`/`files`, `draw.hollow` ayrıntısı, sakal-rüzgâr birleştirme yöntemi.
- **Zeus yıldırım hizası (2026-12-06):** bütün fazlar `faz3` (en parlak `faz4`'ün bir öncesi) çizgisine, yumruğun altındaki birleşimde hizalandı. Katman konumları (`target` x, y 470): ince 841,7 (ön 834,5) · orta 841,7 (ön 835,5) · faz1 846,6 (ön 845,7) · faz2 841,2 (ön 838,5, 1,9° döndürülmüş dosyalar) · faz3 836 · faz4 ve çakma 835,6. Hale dönüş noktası halkanın ölçülen merkezi `pivot [834,4, 375,6]` (eskiden 94 px aşağıdaydı, hale sallanıyordu).
- **Hale dönüşü ve kırmızı patlama (2026-12-06):** `spin` hareketinde `turn` (sakin) ve `fast_turn` (en gürültülü yer): Zeus 54,1 sn ve 5 sn, Poseidon 60 ve 8. `swing`: her bölüm girişinde ekstra dönüş derecesi; hızı girişten 2 bar önce yükselir, 6 bar boyunca yavaşça iner (`motion.passages(..., ease_bars=(2, 6))`); Zeus ve Poseidon 720°. Eski `passage` (1 barda ani) başka tanrılarda aynen duruyor. `effects.burst` (derece): her bölüm girişinde hale tonu bu açıya döner, yaklaşık 2 sn (girişten 0,3 sn önce girer, 1,5 sn tutar, 0,5 sn çıkar; `motion.bursts`). Zeus −45 (kırmızı); Poseidon'da kapalı.
- **Zeus tam video** bu hale ayarlarından önce alındı (`zeus_full.mp4`); hızlı dönüş, swing ve kırmızı patlama için yeniden alınmalı.

## Poseidon: kuru figür, ıslaklık, spiral, hale rengi (2026-12-06)

- **Katmanlar GPT'den, aynı sohbet** (Yunan cildi sohbeti). Ham dosyalar `art/kaynak/poseidon/`: `poseidon-kuru.png` (mercan, deniz atı, damla, tahttan akan su silinmiş figür), `poseidon-mercan-denizati.png`, `poseidon-spiral.png` (yalnız su spirali), `poseidon-islak.png` (ıslaklık: figür pozu aynı, turkuaz gravür, siyah zemin).
- **`05-poseidon-kuru.png`**: kuru figür yerine geçti. GPT figürü yeniden çizdiği için gözler sönmüştü; gözler orijinalden yapıştırıldı. Orijinalle aralarında sadece 2 px sağa kayma vardı (düzeltildi). Kol altı ve başka yerlerdeki siyah boşluklar şeffaflaştırıldı (koyu ve 150 pikselden büyük bölgeler).
- **`05b-mercan.png`** (`mercan`): mercanlar ve iki deniz atı, kayma yok. Hareket: `breathe`, `sway` 0,3°/9 sn, `energy_glow` 0,15, `bass_glow` 0,2.
- **`05c-spiral.png`** (`spiral`, `screen`): Triton sapına sarılı su spirali. Elin üstünden geçen kısım silindi (deri maskesi). Gürlüğe bağlı `loudness.gain` [[0,1.05],[0.3,2.4],[1,3.9]] ve `hue` [[0,15],[0.6,35],[1,60]] (sakinde turkuaz, yüksekte mavi-mor, en yüksekte beyaza yanar). Kullanıcı: "bayağı iyi".
- **`05d-islak.png`** (`islak`, `screen`): GPT'nin ıslaklık gravürü ışık katmanı olarak kuru figürün hemen üstünde. Tek başına katman olarak "yalnız ıslaklık" istemi iki denemede de çalışmadı (ilk deneme farklı poz çizdi, ikincisi figürün tamamını çizdi); fark alma ve parlak nokta maskesi de gürültülü çıktı. Ama ışık katmanı olarak damlaları ve ıslak parlamayı veriyor. `loudness.gain` [[0,0.75],[0.3,1.5],[1,2.7]], `hue` [[0,15],[1,35]].
- **Tahttan akan sular:** kodla ayrılamadı (fark kopuk parçalar verdi). GPT'den ayrı katman olarak istenebilir, henüz istenmedi.
- **Sap dönüşü (`twist`)**: yeni efekt (`engine.py`, `shaders/layer.frag`). Sarmalı sap ekseni boyunca bir adım kaydırıp iki fazı karıştırarak sanki yerinde dönüyormuş gibi gösterir. Parametreler: `axis`, `dir`, `range`, `fade`, `pitch`, `period`, `heat`. Kullanıcı etkisini yetersiz buldu; sahnede kapalı, yerine renk değişimi var.
- **Hale** (`hale-cember`): `blend` `screen` (siyah zemin gitti, Zeus'taki gibi). `hue` enerjiyle [[0,-190],[0.3,-228],[0.6,-205],[1,-190]] (deniz mavisi, teal, gökyüzü mavisi); bölüm başlarında `burst` -15 (≈2 sn altın/mercan turuncusu). Halka kaynağı altın olduğundan 0° altın, -190° mavi. Beyaz renk kaydırmayla çıkmaz, yalnız parlaklıkla.
- **Alt ornament geri geldi**: Zeus'taki psikedelik labirent (`09-ornament-alt.png`, aynı dosya), ışıkla merkezden dışa çizilir. Çizim ucu renkleri Poseidon'a göre: teal [90,225,230], deniz mavisi [120,175,255], altın [255,215,130]. Karar: ornament rengi tanrıdan tanrıya yalnız çizim ucunda değişir. Tanrı ismi Yunan cildinde yazılmıyor (başlık sabit; öneri, kullanıcı yanıtı bekleniyor).
- **Suno** (Yunan parçaları): 12 tanrının hepsi üretildi (her biri iki versiyon). Suno stil metnine "swift" yazılmaz: sanatçı adı filtresi (Taylor Swift) tüm isteği reddetti; Artemis "fast and deadly" olarak düzeltildi. Metin dosyaları: `yunan-suno.md`, `yunan-suno-denemeler.md`.
- **Önizleme parçası**: Poseidon'un tüm still ve previewları Zeus sesiyle (`zeus_wrath.wav`) alındı; gerçek Poseidon parçası henüz seçilmedi. Zeus tam videosu bu halenin yeni ayarlarından önce çıktı.

### Akıntı katmanı, başlık rengi (2026-12-06, akşam)

- **`05e-akinti.png`** (`akinti`, `screen`, `islak`ın hemen üstünde): GPT'ye orijinal Poseidon verilip "yalnız tahttan akan sular, siyah zemin" istendi, ilk denemede temiz geldi (iki yan şelale). Ham: `art/kaynak/poseidon/poseidon-akinti.png`; 2 px sağa kaydırıldı (kuru figürle aynı kayma). `loudness.gain` [[0,1],[0.3,1.6],[1,2.6]], `bass_glow` 0,2.
- **Başlık ("MYTHOS TRANCE") rengi tanrıya göre, sabit** (enerjiyle değişmez; ornamentler altın kalır). Poseidon: koyu lacivert (`hue` 172°, `loudness.gain` 0,72; koyu dalga zemininde okunurluğu sınırda, parlaklık artırılırsa mavi-beyaza döner). Zeus: orijinal altın. Önceki denemeler: teal (hue 135), elektrik mavisi (Zeus için hue 170) ve elektrik sarısı reddedildi/kullanıcı kararıyla altın bırakıldı.
- **Yeni oturum**: sıradaki işler `notlar/oturum-istemi-yunan.md` içinde.

## Hale kuralları (2026-12-07, Hera ile belirlendi)

- Halenin çevresinde koyu gölge, siyah hâle ya da leke olmaz. GPT'nin halka çevresine çizdiği siyah-yeşil gölge opak çizilince sahnede koyu leke gibi ayrık durur. Hale katmanını sahneye koymadan önce zemini temizle: eşik (parlaklık ≥ 70) ile nesneyi bul, içindeki delikleri doldur, geri kalanı saf siyaha çek, kenarı 1 px yumuşat. Ham dosya `art/kaynak/<tanrı>/` altında olduğu gibi kalır.
- Hale boyutu bütün tanrılarda aynıdır (Zeus ölçeği, halkanın kendisi). Süs (sarmaşık gibi) ekleniyorsa halka aynı boyda kalır, ölçek sahnede süse göre ayarlanır.
- Hale rengi: altından tanrının kendi rengine kayar. Renkli süsü (sarmaşık) olan halede hue kayması kapalıdır, enerji yalnız parlaklıkla değişir.
- Hera: ince dikenli sarmaşıklı hale (`hera-04-hale-ince-sarmasik.png`), halka Zeus boyunda. Büyük yaprak, zambak, buğday ve defne yok.

## GPT katman zemini kuralı (2026-12-07, Hera ağaçlarıyla belirlendi)

- Katmanlarda zemin rengi nesnenin renginden en uzak olanı seçilir:
  - **Yeşil (#00FF00):** yeşil olmayan nesneler (Poseidon, Ares, Aphrodite, Hades, Hermes, Hephaistos). Motor `green` anahtarını zaten tanır.
  - **Macenta (#FF00FF):** yeşil ağırlıklı nesneler (Hera, Demeter, ağaç, sarmaşık, zümrüt). Macenta mor ve pembe ile karışır, onlarda yeşil kullan.
  - **Siyah:** yalnız saf ışık katmanları (hale ışıması, parlama, efekt). Koyu gölgesi olan nesnede siyah kullanma: gölge de silinir.
- Macenta zemin için istem: "the ENTIRE background everywhere else must be a perfectly flat, solid pure magenta (#FF00FF) with no gradient, no glow and no shadow, and no magenta anywhere inside the object."
- Macentayı ben alfaya çeviririm (motorda değişiklik yok): `min(R,B) - G > 70` ve büyük bağlı bölge arka plan, kenarda 1 px kısma, kenarda R ve B'yi G'ye çekerek macenta halesini sil, küçük benekleri de arka plana kat. GPT'nin zemini tam düz vermediği (alta doğru koyulaşan macenta) görüldü, eşik buna göre ayarlı.
- Kapak referans verilip "yalnız şu parça" istenmesi (Poseidon akıntısı, Hera ağaçları) en iyi sonucu veriyor.

## Hera açılış kuralları (2026-12-07, kullanıcı onayladı)
- Açılışta hiçbir şey açık değil; her şey sıfırdan oluşur. Ağaçlar (`agaclar`) alt süs gibi çizilir: `draw` + `straight` + `hollow`, ağaç diplerinden yukarı (`tip` iki nokta), 1–9 sn, bir kez (`only_opening`). Sonra güçle yavaşça çekilir, patlamada geri gelir (`power.fade` [0.55, 0.9], motora eklendi).
- Üst spiraller (`ornament-tepe`) spiralin merkezinden dışa çizilir (`tip` [[355,105],[1318,105]], 0,5–7,5 sn). Motora eklendi: `draw.tip` birden çok nokta alır (`veins._tips`).
- Alt süs açılış çizimi 14 sn: ortadaki labirent önce, uzun yan bantlar sonradan dışa doğru (kanon gibi).
- Hale: Zeus gibi `blend screen`, `hue` 60° (altın–yeşil arası), `loudness.gain` [[0,1.2],[0.3,1.7],[1,2.3]], `warm` {seconds 30, from 0.55} (motora eklendi: ışığı ilk 30 sn'de yavaşça açar). Normal blend'li opak hale yeşil sahnede mat duruyordu; ekran karışımı daha iyi oturdu.
- **Hale kuralı (tüm Yunan tanrıları):** Hera'nın halesi şablon. Her yeni tanrının halesi aynı biçimde: `blend screen`, aynı boyut, `hue` altından tanrının rengine (Hera 60° yeşile), `loudness.gain` [[0,1.2],[0.3,1.7],[1,2.3]], `warm` 30 sn, açılışta oluşur. Zeus kendi yıldırım renk değişimini korur.

## Alt şerit kuralı (2026-12-07)
Tanrı katmanlarında (manzara, figür, sütunlar) alfa'lı kesimden sonra resmin alt ~25 piksel satırı boş kalıyor ve altından gökyüzü şerit gibi görünüyor. Çözüm: `visualizer/notlar/alta_uzat.py <katman.png>...` son 160 satırı alt kenara kadar esnetir (üst kısım yerinde kalır, hizalama bozulmaz). Hera ve Athena'ya uygulandı; Zeus ve Poseidon figürleri zaten alta kadar iniyor. Yeni her tanrıda katmanlar alfa'ya çevrildikten sonra çalıştır. Önce yedek al.

## Athena hale, kalkan, göz, yıldırım (2026-12-07, kullanıcı)
- Hale artık iki ayrı tam daire katman: `04-hale-halka.png` (Yunan anahtarı) ve `04-hale-celenk.png` (kapalı defne çelengi); eski tek parça halenin altta süsü ve eksenden kayması dönünce asimetri veriyordu. GPT'ye eski halenin görüntüsü referans verilip iki istem gönderildi: (1) yalnız anahtar halkası, tam daire, düz ve önden, altta/üstte süs yok, görüntünün %85'i genişlikte, saf siyah zemin; (2) halkayla aynı merkez ve ölçekte yalnız çelenk, kapalı ve tam simetrik, yapraklar tek yönde, çiçek yok, halka dahil değil. GPT çıktıları görüntü merkezinden birkaç px kaymış geldi: `athena_hale.py` her ikisini kendi dairelerinin merkezinden pivota (834, 461) oturtur (çelenk iç yarıçapı halka dış yarıçapına değecek şekilde 1,15x).
- Yeni parlama katmanları: `03b-goz` (büyük tüylü gözler; iris GPT'den, tüy ışığı kodla, çan eğrisiyle yumuşak geçiş), `03c-simsek` + `03d-simsek-{a,b,c}` (yıldırım kodla ayrıldı, üç bölge ayrı aralıklarla çakar, gözlerin çevresinde çakma yok), `07c-mizrak` (GPT 4 parça), `07d-kalkan` (kalkanın keskin gümüş parlamaları, kodla). Üretim betikleri `visualizer/notlar/athena_*.py`.
- Parlama değerleri Zeus ve Poseidon'la kıyaslandı, düşürülmedi: bu sahnelerde en yüksek gain 2,6-3,9.
- Çelenk ikinci denemesi (kullanıcı: yeni çelenk eskisinin aynı büyük yapraklarıyla olsun): ilk çelenk (`athena-hale-celenk-gpt.png`) küçük, sade yapraklıydı, bırakıldı. Halka referans verilip eski halenin aynı büyük yapraklı çelengi tam daire istendi: `athena-hale-celenk2-gpt.png` (kutu 1091x1061, `athena_hale.py` dikeyde 1091/1061 uzatıp tam daire yapar; kutupsal açılım + aynalama denemesi yaprakları bozdu, bırakıldı).
- Elbise altı boşlukları (2026-12-07): `05-athena.png` kumaş kıvrımları arasında ve kalkanla elbise arasında alt kenarda saydam yarıklar vardı, arkadaki hale oradan görünüyordu. 51 px kapanışla kapatıldı, renk inpaint ile dolduruldu; önceki hâli scratchpad'de `05-athena-delik-onceki.png`. Hera ve diğer tanrılarda aynı kontrol gerekir.
- Athena yıldırım trafiği (2026-12-07, kullanıcı): başta sakin oluşum (`simsek` `warm` 25 sn, sıfırdan), sonra çatırtı (`simsek-cakma-{a,b,c}`: `warm.after` 25 sn). Sabit ışık 23 barlık döngüyle ara sıra kaybolur (14 bar görünür, 2 sönme, 4 yok, 3 geri geliş); geri geldiği anda `simsek-donus` (aynı yıldırım, gain 1,5-3,0) 1,5 bar boyunca çakar. Motora `warm.after` eklendi. Bar uzunluğu müziğe bağlı, Athena'nın kendi parçası gelince bakılacak.
- Çelenk üçüncü denemesi (kullanıcı: eski halenin buğdayındaki desenler gitmişti): GPT'nin çelenkleri yaprak desenini sadeleştirdi, bırakıldı. Artık eski halenin kendi çelengi kullanılıyor (`04-hale-eski.png`, `athena_hale.py` `old_wreath`): halka dışındaki kısmı (r > 366), alttaki çiçek (amblem) korunmuş ve 180 derece döndürülmüş kopyası üst açıklığa konmuş, sağ yarı sola aynalanmış, 0,896 ölçekle yeni halkanın dış kenarına oturur. Üstte ve altta birer amblem = 2 katlı simetri.
- Hale dördüncü ve güncel hâl (kullanıcı eski halenin görselini gösterdi: halka + dal sapları + defne, tam çember + dış çelenk): eski halenin halkası zaten tam daire (iç delik 632x633), sap ve yapraklar halka şeridinin üstünden geçtiği için halka ve çelenk ayrılınca desenler gidiyordu. Bu yüzden `athena_hale.py` `old_full`: eski halenin bütünü tek katman (`04-hale-tam.png`), sağ yarı sola aynalanmış, alt çiçek yerine üstteki temiz şerit döndürülüp konmuş; çiçekler (r > 366) ayrı `04-hale-amblem.png` katmanında (üst + alt). Sahnede `hale` + `hale-amblem`; GPT halka/çelenk dosyaları (`04-hale-halka.png`, `04-hale-celenk.png`) kullanılmıyor.

## Ek katmanlar GPT'den, kapağa hizalı (2026-12-08, Dionysos ilk)
- Yeni GPT konuşması "Katman Görseli Oluşturma" (https://chatgpt.com/c/6b17ff02-31d8-83ea-9e8d-98cef84fb6c0); istemler İngilizce olabilir, zemin siyah ya da yeşil/macenta, kesmesi kolay olan seçilir. Gök ışığı için "kapaktaki gökyüzünü ışık katmanına çevir, koyu kısımlar siyah" demek işe yaradı; "ışık, mor" demek şimşek çizdirdi.
- GPT'nin nesne katmanları kapakla birebir oturmuyor. `visualizer/notlar/katman_hizala.py <kapak> <girdi> <çıktı> <black|green|magenta> [ecc_min]`: her parçayı çok ölçekli şablon eşlemesi ve ECC ile kapağa oturtur, rengi kapaktaki alana (LAB) çeker; ECC < 0,5 olanı atar. Ham GPT dosyaları `art/kaynak/<tanrı>/gpt-ham/`.
- Dionysos: `03-gok-parilti.png` (gök ışığı, ham), `03b-ay.png` (kapaktaki ayın yerine ve boyuna, merkez 1465,5/84,5 r 46,3, siyah zeminli RGB), `07-asa-kadeh.png` (hizalı, siyah zemin), `07b-altin-suslemeler.png` (RGBA; hizalanan: taç, broş, kemer, iki sütun başlığı; kol bantları uyuşmadığı için atıldı).
- Elde tutulan nesneler (Dionysos asa ve kadeh, 2026-12-08): GPT'nin yeniden çizdiği nesne katmanı parmakların üstüne biniyordu. Çözüm: figür katmanından (`05-dionysos.png`) el ve parmak çokgenleri kesilip `07c-eller-on.png` (RGBA) yapıldı, nesne katmanının (`07-asa-kadeh.png`) üstüne konur. Sıra: figür, asa-kadeh, eller-ön. Çokgenler elle çizildi (kapak koordinatı, asa eli x 380–507 y 221–376, kadeh eli x 1137–1252 y 284–440). Başka tanrıda elde nesne varsa aynı yöntem.

## Hale boyutu kararı (2026-12-08, kullanıcı)
- Hale boyutu tanrı başına seçilir (sabit değil): halka başlığın ("MYTHOS TRANCE") harflerini kesmeyecek boyda olmalı. Zeus 1,73 ölçekte zirvede başlığı kesiyordu (altın hale + altın başlık); Hera 1,544. Önceki "bütün tanrılarda aynı boyut" kuralı kalktı.
- Zeus incelemesi (Opus, 2026-12-08): video eski (6 Aralık), başlangıç karanlıktan kurulmuyor, bitişte tam kararma yok (post.frag outro 0,4 -> 1,0), başlık/ornament Hera düzenine alınacak, yıldırım zirvede düz beyaz banda dönüyor. Henüz uygulanmadı, kullanıcı videoyu inceliyor.

## Kalite kontrol betiği (2026-12-08)
- `python visualizer/notlar/kalite_kontrol.py visualizer/scenes/<tanrı>.json [--still kare.png]`: sahneyi dosyalardan okuyup rutin ölçümleri basar (kapağa hizalama, yarı saydam nesne, alt şerit boşluğu, kenar açığa çıkması, müzik tepkisizliği, kullanılmayan dosyalar, looks eşleşmesi, opacity anahtarı, ilk karede açık katmanlar, still'de parlaklık ve patlamış piksel yüzdesi). Hiçbir şeyi değiştirmez. Opus incelemesine bu çıktı, birkaç kare ve değişiklik farkı verilir; görsel yargı Opus'ta kalır.
- Bilinen yanlış alarmlar: seyrek ışık/çatlak katmanlarında "alt şerit", ince başlık ve süs çizgilerinde "yarı saydam"; açılışta "ilk karede açık" uyarısı Zeus ve Dionysos'ta gerçek (açılış henüz karanlıktan kurulmadı).

## Başlık rengi (2026-12-09)
Bütün Yunan sahnelerinde "MYTHOS TRANCE" başlığı Zeus ile aynı: `baslik` katmanı, ortak başlık görseli (md5 aynı), hue 0, loudness gain 0.95, tint 0 (Hera/Athena/Dionysos'ta tint 1 ama hue 0 olduğu için aynı görünür). Poseidon'da hue 172 ve gain 0.72 vardı (lacivert, okunmuyordu); düzeltildi. Yeni Yunan sahnesinde başlığı Zeus'tan kopyala.
