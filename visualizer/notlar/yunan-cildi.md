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
