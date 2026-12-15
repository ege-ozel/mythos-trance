# Güncel durum ve klasör haritası

Son güncelleme: 1 Aralık 2026. **Buradan başla.**

## Klasör haritası

```
art/                       görseller: ana malzeme, git dışında, silinmez
  kapaklar/                tanrı kapakları
  katmanlar/<tanrı>/       sahnede kullanılan katmanlar
  denemeler/               kullanılmayan görseller
visualizer/
  *.py, shaders/           motor
  scenes/<tanrı>.json      sahne ayarı (kayra-han.json üretilir, elle değiştirilmez)
  series/gods/<tanrı>.json tanrı tanımı: kayra-han sahnesi buradan üretilir
  tests/                   testler
  notlar/                  bu dosya, seri-otomasyonu.md, katman-talimatlari.md, gecmis/
  out/<tanrı>/             o tanrının videoları (git dışında)
  out/arsiv/               eski ara kareler ve deneme betikleri
```

## Taban hal (kabul edilen)

| | Tengri | Kayra Han |
|---|---|---|
| Alt kilim motifi | buz mavisi–mor gradyan, kick'te neon | altın–bakır |
| Semboller | döner, 8 barda bir hızlanır | aynı |
| Işık | su pırıltısı; ana bölümlerde 8 barda bir nöbet: nebula açık / su kısık, sonra su parlak / nebula yarı (`turns`) | beyaz şelalelerde aynı pırıltı |
| Karakter | göz kırpar, pelerin durağan | gözler arada sönük, bölümde yanar; taht 8 barda bir ışıklı haline dönüşür |
| Gök | nebulalarda uçtan dışa akan ışık; her kick bir dalga yollar, öncekiler kesilmeden yoluna devam eder; damarlar bölüm girişinde (%12'den) ve bölüm içinde 16 barda bir (%35'ten) yeniden çizilir (`draw`) | gezegenler kendi etrafında döner; ağaç altın → bakır → zümrüt |
| Adalar | – | yedi ayrı ada, yavaş süzülür |

## Kurallar (kullanıcı kararı)

- Tengri'de kartal yok (kullanıcı kaldırttı, 1 Aralık 2026). Görseli `art/katmanlar/tengri/11-kartal.png`; uçan katman ve ara poz altyapısı (`kind: "flyer"`, `inbetween`) motorda duruyor.
- Boyalı şekli büken, dalgalandıran efekt yok.
- Dağlarda ve adalarda kick'le sekme yok.
- Hareket mümkün olduğunca ışıkla: pırıltı, parlama, renk, solma.
- Alt motifin arkasında dik spektrum çizgisi yok; motifler yeterli.

## Güç eğrisi (1 Aralık 2026, önizleme aşamasında)

Üç videoda da efektler ortak bir eğriyi izler: 0–3 sn tam güç, ilk kick girişinde ve uzun aralardan dönüşte tam güç, uzun aralarda yavaş sönme. Ayrıntı: [güç eğrisi](guc-egrisi.md). Bağlı katmanlar: Tengri'de iki nebula, göz, su; Kayra Han'da altın ağaç (artık çizilir ve içinden nabız akar), şelaleler, taht; Ülgen'de yıldırımlar, güneş girdapları, pencereler, taht. Alt motif bağlı değil. Önizlemeler: `out/<tanrı>/<tanrı>_guc_preview.mp4` (0–12 sn ve ilk girişin 6 sn öncesinden 16 sn).

## Videolar

| Dosya | Ne |
|---|---|
| `out/tengri/tengri_full.mp4` | **Güncel** tam Tengri, 7:00, 1080p (nöbet ve kesilmeyen dalga dahil) |
| `out/kayra-han/kayra-han_full.mp4` | **Güncel** tam Kayra Han, 5:36, 1080p |
| `out/<tanrı>/<tanrı>_full_telefon*.mp4` | Aynılarının 720p telefon kopyaları ve parçaları |
| `out/tengri/tengri_tam_2026-12-01.mp4`, `out/kayra-han/kayra-han_tam_2026-12-01.mp4` | Eski tam videolar |
| `out/<tanrı>/*preview*.mp4` | Kısa önizlemeler |

Diğer eski videolar (51 dosya) 1 Aralık 2026'da Çöp Kutusu'na taşındı.

Çizim komutu (çıktı `out/<tanrı>/` altına yazılır):

```powershell
python -m visualizer.render full --scene visualizer/scenes/kayra-han.json --audio "<parça>.wav"
```

## Bu ana kadar yapılanlar

1. Tengri v1: katmanlı sahne ve motor.
2. Tengri v2: bölüme göre renk, kilim motifi, madalyonlar; tam video.
3. Seri araçları (`series/`), ikinci tanrı Kayra Han; tam video. Süreç: [seri otomasyonu](seri-otomasyonu.md).
4. Kayra Han: ağaç renk döngüsü (`looks`), ışıklı taht (`morph`), gözler, yedi ayrı ada (`islands`).
5. Denenip kaldırılanlar: adaları ön-arka yüzle döndürme (şekiller parçalandı), pelerin dalgası, kick sekmesi.
6. Şelale pırıltısı (`shimmer`), gezegen dönüşü (`planets`), nebula akışı (`flow`).
7. Nebula damarlarının çizilmesi (`draw`, `veins.py`): kullanıcı çok beğendi, Tengri'ye eklendi.

Eski ayrıntılar: [v1](gecmis/v1-onizleme.md), [v2](gecmis/v2-deneme.md).

## Açık işler

- **Adaların kendi etrafında dönmesi:** tek veya iki boyalı yüzle temiz olmuyor. Gerçek dönüş için adaların 3 boyutlu modeli gerekir (görselden model üreten bir servis; hesap ve indirme onayı ister).
- Tahtın oymalarını da aynı yöntemle çizme: denendi, sahneye eklenmedi.
- 3D ada araştırması (1 Aralık 2026): [Meshy](https://www.meshy.ai/pricing) ücretsiz planı ayda 100 kredi, GLB indirme, CC BY 4.0 (ticari kullanım atıfla); aylık üretim sayısı sınırlı. Yerel Hunyuan3D 2.1 ekran kartı belleğine sığmıyor (yalnız şekil için 10 GB). Tripo'nun koşulları doğrulanamadı.
- Meshy denemesi için tek ada görseli hazır: `art/denemeler/kayra-han/meshy-ada-1.png` (kaynak ada küçük, yaklaşık 200×230 piksel; büyütüldü). Hesap açmak ve model indirmek kullanıcıda / onayında.
- Ülgen katmanları ayrı bir oturumda hazırlandı: [not](ulgen.md). Üç videonun motoru ve render'ı artık ana oturumda.
- Güç eğrisi önizlemeleri kullanıcı onayı bekliyor; tam videolar eğrisiz, onaydan sonra üçü de yeniden çizilmeli.
- Kayra Han yazı gölgesi (`titles.shadow: 0.85`) eklendi, tek karede gösterildi (`out/kayra-han/kayra-han_golge_karsilastirma.png`); tam video gölgesiz, onaylanırsa yeniden çizilmeli.
- Dal `feat/tengri-visualizer`: GitHub'a gönderilmedi, birleştirilmedi.

## Güç eğrisi tam renderları (1 Aralık 2026)

- `out/<tanrı>/<tanrı>_full.mp4` artık güç eğrisini içeriyor, Tengri'de kartal yok. Süreler doğru (7:00, 5:36, 4:39), ffmpeg kod çözme hatasız. Eskiler `*_full_guc-oncesi.mp4`.

## 4. video: Kuyaş

- Kapak `art/kapaklar/4.Kuyaş (1).png` (16:9). Parça `4.Kuyaş.wav`. Tanrı dosyası `series/gods/kuyas.json` (5 katman: gök, hale, bulutlar, dağlar, Kuyaş).
- Katmanlar ChatGPT'de üretildi ("Create Sky Layer" sohbeti), hepsi kabul edildi; indirilmedi. Hale ve figür kapaktakinden küçük çizildi, yerleşimde `scale` gerekecek. Sıra: indir → `intake` → `scene` → `still` ayarı → `report` → `preview`.

## Erlik (kapak 13)

- `series/gods/erlik.json`: 4 katman (gök, kale, iblisler, taht), hepsi ChatGPT'de "ERLİK" sohbetinde üretildi (1 Aralık 2026); indirilmedi. Kapak yeşil: yeşil zeminli katmanlar `intake` sırasında anahtarlanıyor mu kontrol edilecek (figür koyu yeşil, zemin parlak #00FF00). Sohbette ayrıca Meshy için yeşil zeminde Erlik+taht var (parlamayan gözlü).
- Parça: `Erlik Han Project` klasöründe WAV henüz yok/bakılmadı.

## Umay (kapak 5, 2 Aralık 2026)

- `series/gods/umay.json`: 6 katman (gök, hale, kanatlar, manzara, ağaçlar, Umay). Hepsi ChatGPT'de üretildi, indirildi, `intake` ile `art/katmanlar/umay/` altına alındı; `scenes/umay.json` yazıldı. Taslak kare: `out/umay/umay_still.png`.
- Açık: ağaç ve rüya kapanlarının kenarında mor yeşil-sızıntısı; hale kapaktakinden küçük (sahnede büyütülecek).
- Kuyaş ve Erlik de aynı aşamada (katmanlar alındı, sahne yazıldı); hepsinde `still` ayarı, `report` ve `preview` sırada.
- Sıradaki tanrılar: Ay Ata, Yel Ana, Mergen, Tulpar, Asena, Kızağan, Albastı.

## Ay Ata (kapak 6, 2 Aralık 2026)

- `series/gods/ay-ata.json`: 5 katman (gök, halkalar, bulutlar, şehir, taht). Üretildi, indirildi, `intake` ile alındı, `scenes/ay-ata.json` yazıldı; taslak kare `out/ay-ata/ay-ata_still.png`.
- Açık: taht kapaktakinden büyük çizilmiş (sahnede `scale` ~0,85 gerek), halkalar küçük, yazı kutuları ve motif ince ayar.
- Sıradaki: Yel Ana, Mergen, Tulpar, Asena, Kızağan, Albastı.

## Açık düşünme konuları (2 Aralık 2026, kullanıcı izleyince)

1. **Kayra Han ve Kuyaş: durağan gözler iyi olmadı.** Kayra'da gözler `effects.eyes` ile iki küçük elips (yarıçap 8 ve 5 px), kick'siz aralarda `rest: 0.0` (sönük), yalnız güçte (`flare`) parlıyor; Kuyaş'ta göz efekti hiç tanımlı değil. Fikirler, tavsiye sırasıyla:
   - Gözler hiç sönmesin: yavaş "nefes" (örn. 0,35–0,6 arası, 3–5 sn periyot) ve ara sıra çok yavaş göz kırpma (parlaklık kısa süre düşer).
   - Elips yerine yumuşak kenarlı, boyalı gözün şeklini izleyen maske (iris çevresinde ince hale); bass'ta hafif tepki, güçte `flare`.
   - Kuyaş için göz yerine alın/göğüs güneş madalyonunu (gökte ışıldayan nokta) kalp atışı gibi atıt; yüz zaten ışıkta eriyor.
   - Karar için kısa denemeler: Kayra'da 4 sn'lik üç göz varyantı kıyaslanır.
2. **Kayra Han: uçan adalar kendi etraflarında dönmüyor.** Sahnede `islands.swivel.amount` 0 (dönme hissi kapalı; boyalı sanata zarar vermemek için), yalnız `rock` ve `bob` var. Düzgün dönüş sahte olur (2B). Yapılacak, tavsiye sırasıyla:
   - Işıkların yanıp sönmesi: adalardaki tapınak pencerelerinin sıcak küçük ışıkları (parlak ve küçük lekeler) her biri kendi fazında, yavaş kırpışsın (yeni `effects.lights`, `twinkle`'a benzer ama ada katmanında yerel parlak noktalar için). Hiçbir şey yer değiştirmez.
   - Şelale pırıltısı zaten var (`shimmer`); güçte artıyor.
   - İstenirse `swivel.amount` düşük bir değerle (0,02–0,04) yeniden denenir; "bükme yok" kuralı yüzünden varsayılan kapalı kalmalı.
   - Gerçek dönüş yalnız 3D ada (Meshy araştırması) ile mümkün; ayrı iş.

3. **Ornamentler (boncuk/madalyon, alt süs) kapaktan sökülünce kesik geliyor** (Kayra Han'da yazıya değen yerler eksik; Ülgen'deki gibi bütün ve firesiz olmalı; kullanıcı örnek olarak tam, altın, yuvarlak bir madalyon görseli verdi). Önerilen yol:
   - Yazıyı ve ornamenti kapaktan söküp yamamak yerine ChatGPT'ye **iki ayrı görsel** ürettirmek: (a) yalnız başlık yazısı, (b) yalnız ornament/madalyon (bütün, yazıdan bağımsız, siyah zeminde). Her biri için 1–2 versiyon alınıp en iyisi seçilir.
   - Ornament ayrı katman olunca ona yıldırım/akış gibi efektler verilebilir: `draw` (damar boyunca çizilme), `flow` (kick'te yayılan ışık), `power` (açılışta ve girişlerde tam güç, parlama/sönme); kick ışığı bugün kodla çizilen alt motifte, madalyon tarafı için aynı ışık motoru kullanılır.
   - Bugünkü yöntem (`titles.boxes` ile kapaktan sökme + kodla çizilen motif) çalışıyor ama kesik kenarlar çıkarıyor; yeni yöntem tanrı dosyasında `titles` yerine ayrı katman (`baslik`, `ornament`) olarak denenir, önce Kayra Han'da.

## Yel Ana (kapak 7, 2 Aralık 2026)

- `series/gods/yel-ana.json`: 5 katman (gök, fırtına, şimşek, toprak, Yel Ana). Üretildi, indirildi, `intake` ile alındı, `scenes/yel-ana.json` yazıldı; taslak kare `out/yel-ana/yel-ana_still.png`.
- Parçanın WAV'ı henüz yok (`7.Yel Ana Project` içinde yalnız .als); render için gerekli. Taslak kare başka parçanın sesiyle alındı, yalnız görüntü içindir.
- Açık: figür kapaktakinden küçük ve sola kaymış (yerleşim), şimşek/sembol katmanı güçte parlatılacak, alt ornament kesik (madde 3).
- Sıradaki: Mergen, Tulpar, Asena, Kızağan, Albastı.

## Mergen Han (kapak 8, 2 Aralık 2026)

- `series/gods/mergen.json`: 4 katman (gök, takımyıldız, adalar, Mergen). Üretildi, indirildi, `intake` ile alındı, `scenes/mergen.json` yazıldı; taslak kare `out/mergen/mergen_still.png` (başka parçanın sesiyle, yalnız görüntü).
- Parçanın WAV'ı yok (`Mergen` klasörü adı yok; listede 8. parça görünmüyor).
- Açık: okçu kapaktan farklı, boydan ve dinamik pozda çizildi; yay üstü başlığa değiyor, yerleşimde `scale` ve `target` ayarı gerek. Adalar küçük çizilmiş.
- Sıradaki: Tulpar, Asena, Kızağan, Albastı.

## Tulpar (kapak 9, 2 Aralık 2026)

- `series/gods/tulpar.json`: 7 katman: gök, takımyıldız, manzara, kanatlar, Tulpar, **baslik** (yalnız yazılar), **ornament** (üst süsler, alt friz, yan rün sütunları). Üretildi, indirildi, `intake` ile alındı; `scenes/tulpar.json` yazıldı; taslak kare `out/tulpar/tulpar_still.png`.
- Başlık ve ornament katmanları kapaktan söküp yamamaya göre bütün ve kesiksiz geldi (Tulpar'da deneme). Ayrı katman olarak sahneye henüz bağlanmadı (`titles.boxes` hâlâ kapaktan söküyor); sıradaki iş.
- Kural (kullanıcı, 2 Aralık): bundan sonra her tanrıda isim ve ornament ayrı katman. Daha önce yapılan Kuyaş, Erlik, Umay, Ay Ata, Yel Ana, Mergen için de ayrıca alınacak (Kayra Han, Ülgen, Tengri sonra).
- Parçanın WAV'ı yok: Yel Ana, Mergen, Tulpar.

## Karar ve sıra (2 Aralık 2026, kullanıcı)

- **Adalar:** döndürme yok; ışık kırpışması yapılır (pencere ışıkları kendi fazında). Şelale pırıltısı zaten var. Dönüş işi yapılmaz.
- **İsim ve ornament katmanları her tanrıda eşit olacak** (Tengri, Kayra Han, Ülgen dahil). Sıra: Tengri → Kayra Han → Ülgen → Kuyaş → Erlik → Umay → Ay Ata → Yel Ana → Mergen → Tulpar (Tulpar'da var). Önce hepsinin görselleri alınır; sonra aynı sırayla baştan yerleşim ayarı.
- **Üç not** (göz, ada ışığı, ornament) yerleşim ayarından sonra uygulanır, ilk iş Kayra Han'da.
- **WAV'lar** (Yel Ana, Mergen, Tulpar ve sonrakiler) kullanıcıdan gelecek.
- Asena, Kızağan, Albastı en sonda.

- **MYTHOS TRANCE yazısı (kullanıcı, 2 Aralık):** tek bir yazı görseli alınıp her videoda kullanılacak, rengi tanrıya göre ayarlanacak. Bundan sonra `baslik` katmanları yalnız tanrı adını içerir; "MYTHOS TRANCE" istenmez. Mevcut `baslik` görsellerindekiler (Tulpar, Kuyaş, Tengri) kullanılmayacak ya da yazı ortak katmanla değiştirilecek.

- **İsim/ornament görselleri alındı (2 Aralık):** Tengri (`art/katmanlar/tengri/12-baslik.png`, `13-ornament.png`), Kayra Han (`09-baslik.png`, `10-ornament.png`), Kuyaş, Tulpar (tanrı dosyasında). Sahnelere henüz bağlanmadı. Sırada Ülgen.
- Ülgen: `art/katmanlar/ulgen/12-baslik.png`, `13-ornament.png` alındı. Sırada Erlik, Umay, Ay Ata, Yel Ana, Mergen (Kuyaş ve Tulpar tamam).

- **İsim ve ornament görselleri tamamlandı (2 Aralık):** Tengri, Kayra Han, Ülgen, Kuyaş, Erlik, Umay, Ay Ata, Yel Ana, Mergen, Tulpar. `baslik` ve `ornament` dosyaları katman klasörlerinde; sahneler (`series scene --force`) yeniden yazıldı. Henüz yerleşim ve `titles.boxes` değişikliği yok: sahne yazıları hâlâ kapaktan sökmeye devam ediyor, ayrı katmanlar çizime bağlanacak (sıradaki iş).

## Tengri: isim ve ornament katmanları sahnede (2 Aralık 2026)

- `scenes/tengri.json`: `baslik` (12-baslik.png) ve `ornament` (13-ornament.png) siyah zeminli screen katmanı olarak en üste eklendi; `titles.boxes` yalnız boncuk dairesine indi (yazı kapaktan sökülmüyor). Kare: `out/tengri/tengri_still_yeni.png`.
- Açık: ornament ve başlığa `power`/`draw`/`flow` efektleri; ortak MYTHOS TRANCE yazısı; kodla çizilen alt kilim ile ornament friz çakışması gözden geçirilecek.

## İsim ve ornament katmanları bütün tanrılarda bağlandı (2026-12-02)

- Kayra Han (`09-baslik`, `10-ornament`) ve Ülgen (`12-baslik`, `13-ornament`) sahnelerine elle eklendi (sahneler elle ayarlı, `scene --force` kullanılmadı).
- Kuyaş, Erlik, Umay, Ay Ata, Yel Ana, Mergen, Tulpar: katmanlar zaten sahnedeydi; `titles.boxes` içinden alt büyük yazı kutusu çıkarıldı (tanrı dosyası ve sahne).
- "MYTHOS TRANCE": Kuyaş ve Tulpar'ın başlık görselinde var, kutu yok. Diğerlerinde ortak logo gelene kadar kapaktan üst kutuyla alınıyor (Kayra'da ornament çizgilerine değmeyen orta kutular).
- Kareler: `out/<tanrı>/<tanrı>_still_yeni.png` (Yel Ana, Mergen, Tulpar, Erlik Tengri sesiyle).
- Görülenler: kodla çizilen alt kilim motifi hepsinde ornament frizinin üstüne biniyor; Kuyaş'ta parlak figür/aura "KUYAŞ" yazısını okunmaz yapıyor. İkisi yerleşim turunda.

## Yerleşim turu: Tengri (2026-12-02)

- Kilim bandı artık `shield: true` işaretli katmanlara dokunmuyor (sahne `band_mask` kuruyor: başlık kutuları + kalkanlı katmanlar). Eskiden yalnız kapaktan alınan yazıyı koruyordu; yeni yazı katmanının altı kararıyordu.
- Katmanlara `erase: [[x0,y0,x1,y1], ...]` (katmanın kendi pikselleri) eklendi. Tengri'de ornamentin alt frizi `[480,815,1185,941]` silindi: friz boncuğun altında kalıyor ve kilim bandıyla çakışıyordu. Geri açmak için `erase` silinir.
- Tengri ornament efektleri (yıldırımlar gibi): `draw` uç boncukta [838,886], `faint` 0.3 / tekrar 0.5, açılış 2 sn; `flow` 0.2; `power` gain [0.75,1.25], glow 0.3.
- Diğer tanrılarda da sırayla aynısı yapılacak: başlık + ornament `shield`, frizin `erase` kutusu, ornament efektleri.

## Yerleşim turu: Kayra Han (2026-12-02)

- Başlık + ornament `shield`; alt friz `erase [[490,830,1180,941]]`; ornament efektleri Tengri'deki gibi (uç boncuk [836,889], akış rengi altın).
- Gözler (not 1): sönüklüğün sebebi boyalı gözlerin gri-mavi olması, ışığın yalnız `06-taht-isikli` geçişinde gelmesiydi. `eyes` artık `glow` alıyor: boyalının üstüne hep eklenen ışık (molada 0.6'sı, bölümde tamamı), `breath: {period, depth}` ile nefes alıyor. Kayra: `rest 1.0, glow 0.45, breath 6 sn / 0.5`.
- Ada ışığı (not 2, dönme yok): yeni `windows` efekti — katmanın sıcak, parlak pencere ışığını her pencere ayrı alev gibi titretir (gümüş şelaleye ve taşa dokunmaz); `power.windows` ile güçle büyür. Kayra adalar: `windows 0.5`, `power.windows [0.6,1.6]`.
- Kuyaş'ın gözü/göğüs güneşi ve diğer tanrılar sırayla.

## Yerleşim turu: Ülgen (2026-12-02)

- Başlık + ornament `shield`; alt friz `erase [[470,815,1200,941]]`; ornament efektleri (uç boncuk [836,881], altın akış).
- Gözler Kayra'daki gibi: `rest 1.0, glow 0.45, breath 6 sn / 0.5`.
- Not: Ü'nün noktaları parlak tahtın önünde biraz kayboluyor; gerekirse başlığa hafif gölge (titles.shadow gibi) düşünülebilir.

## Yerleşim turu: Kuyaş (2026-12-02)

- Yeni katman ayarı `shadow`: yazı kapaktaki gibi yumuşak koyu kenar alır (yalnız `blend: normal` ile karartır).
- Kuyaş figürü `blend: normal`: ışınların önünde katı duruyor, "KUYAŞ" artık okunuyor. Başlık `normal`, `shadow 0.35` (0.85 altın cüppeyi zeytin rengine koyulaştırıyordu).
- Başlık/ornament: `breathe` hareketi ve renk kayması kaldırıldı (yazı sabit durmalı); `shield`; friz `erase [[335,820,1335,941]]`; ornament efektleri.
- Gözler: `eyes` [814,280]/[844,280], `rest 1, glow 0.45, breath 6/0.5`.
- Göğüs güneşi (kalp atışı): göz çapası göğse [826,382] taşındı; `iris_radius 45`, `kick_glow 0.8`, `ring_opacity 0.5`, `ring_speed 700`, `ring_reach 380` → her vuruşta göğüsten halka yayılır.
- Semboller: karanlık güneşlerin üstüne düşen yıldız ve güneş kaldırıldı; koçboynuzu [392,150], girdap [1280,150].
- Not: kilim bandının koyulaştırdığı yerde cüppe zeytin tonlu görünüyor.

## Yerleşim turu: Erlik (2026-12-02)

- Yeşil perde gözleri ve kılıç runlarını siliyordu → ChatGPT'den (Erlik sohbeti) siyah zemin üstünde ayrı ışık katmanı alındı: `07-isik.png` (gözler, kılıç runları, iblis gözleri, taht runları). Kapakla hizalı.
- Taht katmanındaki kılıç kapaktakinden ~24 px sola, ~15 px yukarıda. Işık katmanı ikiye ayrıldı: `isik` (kılıç `erase` ile çıkarıldı) ve `isik-kilic` (aynı resim, yalnız kılıç; `target` [812,926]). İkisi de `follow: taht`, `bass_glow 0.3`, `power gain [0.7,1.4] glow 0.5`.
- Başlık/ornament: nefes hareketi ve renk kayması kaldırıldı, `shield`; friz `erase [[405,780,1265,941]]`; ornament efektleri (yeşil akış).
- Erlik'in WAV'ı yok; kareler Tengri sesiyle.
- Düzeltme: taht resmindeki yüz kapağa göre (+6, -30) kaymış; göz ışığı ayrı parça `isik-goz` (kutu [785,225,890,268], `target` [842,911]). Boncuk madalyonun merkezine çekildi: `bead [836,883]`, daire r=50 (önce 12 px aşağıdan kesiyordu).
- Kilim bandının boncuk halkaları ve başlangıcı artık sahnedeki boncuk dairesinin yarıçapına göre (`Scene.bead_radius` → `Motif(bead_radius=)`); önce sabit 46'ya göreydi, Erlik'in büyük madalyonunda halka içeride kalıyordu.

## Yerleşim turu: Umay (2026-12-02)

- Mor-pembe saçaklar: yeşil perde temizliği ince çizgilerde (dal, yaprak, düş kapanı) perdenin payını boğulmuş matla fazla sayıp yeşili sıfırlıyordu. Artık her renkte altındaki gibi "gerçekte orada olan perde payı" çıkarılıyor (`_key_green`). Bütün yeşil katmanlarda pembe oran azaldı ya da aynı kaldı; Umay ağaçlar %10.6 → %0.3, Tengri şaman %3.6 → %1.8.
- Boncuk madalyonun merkezine çekildi: `bead [833,875]`, daire r=42 (önce 20 px aşağıdaydı). Kapaklarda Hough ile kaba kontrol: Tengri/Kayra/Ülgen/Kuyaş ≤5 px; Ay Ata, Yel Ana, Mergen, Tulpar sıraları gelince gözle bakılacak.
- Başlık `normal` + `shadow 0.5` (beyaz kanat/elbise üstünde beyaz yazı); nefes ve renk kayması kapalı; `shield`; friz `erase [[475,805,1198,941]]`; ornament efektleri (soluk mavi akış).
- Aya binen koçboynuzu ve karşısındaki girdap sembolleri kaldırıldı.

## Yazı boyutları (2026-12-02)

- ChatGPT Erlik, Umay ve Ay Ata'nın isim yazısını kapaktakinden çok büyük ve yüksek çizmişti. Kapağa şablon eşleştirmeyle (ölçek taraması) oturtuldu: Erlik `scale 0.72` (origin [847,730] → target [850,772]), Umay `0.52` ([844,675] → [822,791]), Ay Ata `0.54` ([838,634] → [814,788]). Kuyaş, Yel Ana, Mergen, Tulpar zaten kapaktaki boyutta.
- Sonra hepsi tek kurala bağlandı (tutarlılık): isim yazısının harf gövdesi (en geniş satırların %25'inden yoğun satırlar, noktalar hariç) tuvalde 150 px; yazı boncuğun x'inde ortalı; gövdenin altı boncuğun 32 px üstünde. `origin` = katmandaki gövde altı/orta, `target` = [bead_x, bead_y-32], `scale` = 150/gövde. Kuyaş ve Tulpar'da başlık görselindeki üst "MYTHOS TRANCE" ayrı parça (`baslik-ust`, yerinde) — isim kayınca o kaymasın diye. Karşılaştırma: `out/yazi_karsilastirma.png`.
- Ay Ata: taht kapağa oturtuldu (scale 0.92, target [830,983]); üstteki ram_horn/swirl sembolleri kaldırıldı (asa ile çakışıyordu); başlık normal + gölge 0.5; boncuk [836,887] r40; ornament efektleri ve frieze silme [440,800,1232,941].
- Alt bant sadeleşti: tüm tanrılarda `"motif": []` — yanlardaki kod motifleri yok, yalnız boncuk halkaları (vuruşla parlayan) kalıyor. Gerekirse sonra ChatGPT ile çizilmiş bir alt ornament denenebilir.
- Üst MYTHOS TRANCE silik çıkıyordu: başlık kesimi harflerin koyu bevel kenarlarını gökyüzü sayıp atıyordu. Yeni bölge biçimi `{"box": [...], "halo": 5}` harflerin 5 px çevresini kapaktan olduğu gibi alıyor; tüm üst kutulara verildi.
- Halo yumuşatıldı (içi dolu, dışa doğru solar); sert kenar koyu leke bırakıyordu.
- Yel Ana: figür 0.88'e küçüldü, target [828,470], normal blend + gölge 0.6 (fırtına şeffaf elbiseden sızmasın); ram_horn/swirl/spiral sembolleri kalktı; üst kutu y1=92 (S'nin altındaki bulut kıvrımı yazıya karışıyordu); boncuk [836,872] r43; başlık/ornament ortak düzen.
- Mergen: figür katmanı kapağa göre 126 px yukarıdaydı; scale 1.04, target [836,1067]. ram_horn/swirl kalktı; boncuk [831,888] r44; başlık/ornament ortak düzen.
- Tulpar: at 0.80 (target [820,821]), kanatlar 0.72 (target [788,402]) — ikisi de kapaktan çok büyüktü. ram_horn/swirl/spiral kalktı; boncuk [837,896] r30 (medalyon küçük); başlık/ornament ortak düzen. Ölçek arama betiği kapak kenarlarına Canny korelasyonu ile çalışıyor.
- Yerleşim turu on tanrı için bitti. Sıradaki: alt ornamentleri ChatGPT'den yeniden almak (1672×941 siyah zemin, sadece alt şerit, medalyon kapaktaki yerinde); kod şerit animasyonunun nereye taşınacağı konuşulacak.
- Alt friz geri açıldı: kod şeridi kalkınca ChatGPT'nin ornament katmanlarındaki alt friz (zaten çizilmişti, `erase` ile silinmişti) tüm tanrılarda yeniden görünür. Ölçüm: frizler kapaktaki yerinde (kayma 0). Karşılaştırma: `out/friz_karsilastirma.png`. Kalan: Kayra'da friz başlığın altında kayboluyor, Erlik'te fazla parlak, Umay'da beyaz elbise üstünde zayıf.
- Friz düzeltmeleri: Kayra ve Umay ornamenti `normal` + `shadow 1.0` (açık zeminde friz kayboluyordu). Erlik'te friz ayrı parça `ornament-friz` (aynı dosya, üstü silinmiş): madalyonu kapağa göre 35 px yukarıdaydı → target [836,505]; `normal`, gölge 0.6, opaklık 0.65, glow 0 (fazla parlaktı). Ana ornament screen'e döndü, alt kısmı silinmiş. Not: büyük karşılaştırma sayfaları ekranda küçülünce gölgeler görünmüyor; tek tek kırpıp bakmak lazım.

## Erlik frizi GPT'den yeniden (2026-12-02)
- Tüm friz istekleri tek ChatGPT konuşmasında: "Generate Erlik Frieze" (chatgpt.com/c/6b1034a4-cd78-83eb-a36c-e4771bf0db47).
- İstek kalıbı: kapaktaki frizin kırpılmış hali referans, 1536x1024, tam simetrik, ortada madalyon, düz siyah zemin (parlayan friz) — yazı, zemin, duman yok.
- Erlik: `art/katmanlar/erlik/08-friz.png`, ornament-friz katmanı scale 0.49, origin [767,496] (madalyon), target [834,877]; kapağa Canny uyumu ile bulundu. Kollar eskisinden kısa, kullanıcı beğendi.
- Tengri isteği aynı konuşmaya gönderildi (gümüş/mor, ortada nazar madalyonu, yeşil #00FF00 zemin), ama ChatGPT günlük görsel hakkı bitti ("wait for more tomorrow"). Yarın aynı mesajı yeniden dene. Referans: kapak 1.1.1Tengri.png, kırpım y 830-941, x 280-1392.
- Erlik tam video (2026-12-02): `out/erlik/erlik_full.mp4`, 8:07, 1080p, kendi parçası `Erlik Han Project/Erlik Han.wav` (7 Nisan; .als 23 Nisan'da kaydedilmiş, yeni mix varsa yeniden çizilmeli). Telefon kopyası `erlik_full_telefon.mp4`.

## Erlik ışık düzeltmeleri (2026-12-02, kullanıcı geri bildirimi)
- Işıklar tek katman: `07-isik-taht.png` (tahtı izler) — üst rünler sütun yüzüne, alt rünler (0.6) bilezik altındaki sütun parçasına, Erlik'in gözleri (0.85, 837,216), kemer kafatası gözleri (1.35, 834,491), kılıç eski kaydırmayla. Eski `isik`, `isik-goz`, `isik-kilic` kopyaları kalktı.
- İblis gözleri ayrı: `07-isik-iblis.png`, iblisler katmanının kendi pikselleriyle, `follow: iblisler` (kayıyor ve nefes alıyor). Eskiden yüzlerinden 80–145 px uzaktaydı.
- Kara gezegen gökten ayrıldı: `01-gezegen.png` (yumuşak kenarlı disk) kendi merkezi (1321.5,249) etrafında döner (`spin` turn 90, müzikle hızlanır); gökteki yeri `01-gok-gezegensiz.png`'de dolduruldu.
- Kule pencereleri: `02-kale-isik.png`, yalnız kapakta yanan sarı pencereler, screen + güç eğrisi. Pencere boşluklarını yakmak iblislerin arkasında leke yapıyordu, bırakıldı. Uzak köprü dokunulmadı.
- Katmanları üreten betikler: `notlar/erlik/` (depo kökünden çalıştır).

## Umay düzeltmeleri (2026-12-02)
- Kanatlar kapaktakinden çok büyüktü (ekranı enine kaplıyordu): scale 0.70, origin [833,360] (iki kanat kökünün ortası) → target [836,390]; kanat uçları kapaktakilerle örtüşüyor. Hale (yıldız halkası) uyumlu, dokunulmadı.
- Avuçlardaki ışık küreleri (kapakta var, figürde yoktu): `09-kureler.png`, figürü izler, kick ve bas ile parlar. Betik: `notlar/umay/kureler.py`.
- Çadır kapı/pencere ışıkları: `04-manzara-isik.png`, manzarayı izler, güç eğrisiyle. Betik: `notlar/umay/cadir_isik.py`.
- Tam video: `out/umay/umay_full.mp4` (5.Umay.wav).

## Erlik son hali ve temizlik (2026-12-04)
- Yıldırım kafatasının arkasından geçer (`14-simsek-kafa-arkasi.png`); kafatası `yields` efektiyle bir yıldırımda kalır, sonraki iki yıldırımda tamamen kaybolur (`pattern [false,true,true]`, `hold`), altında kafatasız gök yaması `01-gok-kafasiz.png`. Betik: `notlar/erlik/simsek_kafa_arkasi.py`.
- Gezegen ikiye ayrıldı: dönen ışık halesi (screen) + sabit kara küre (`notlar/erlik/gezegen_ayir.py`). Kılıç ışığındaki siyah dikiş `kapak_katmanlari.split()` içinde dolduruluyor.
- Kod amblemleri ve sancak denemeleri Erlik'ten kaldırıldı. Tam video: `out/erlik/erlik_full.mp4`.
- Temizlik: `_guc-oncesi` yedekleri, loglar ve telefon kopyası kalıcı silindi (kullanıcı isteği); `out/` içinde her tanrının yalnız son tam videosu var.

## Kuyaş (2026-12-04)
- Figür: sönük hâl ana katman (`05-kuyas-sonuk.png`), parlak figür güçle screen olarak yanar; figürde nabız yok, kick halkası kapalı.
- Hale ikiye ayrıldı (`notlar/kuyas/hale_ayir.py`): iç halka hep görünür ve yavaş döner, dış runik halka ters döner, güçle uyanır, nabız onda.
- Huzme (`10-huzme.png`) ve 4 bar sonra parlayan ikinci kat; arka yıldırım (`08-isima.png`) 2 bar kaymalı. Uç ışıkları turuncu.
- Ön bulut sağ/sol ikiye bölündü (`notlar/kuyas/on_bulut_ikiye.py`), figürün arkasında perde gibi açılır. Arka bulutlar dağılıp geri gelir, gezegenler kendi etrafında döner.
- Ara bölüm (2:02–2:33): hale tersine söner ve sönük kalır, `isima-ara` her 4 barda arka yıldırımı çizer, 2:33'te hale yeniden çizilir. Kod: `DrawClock` `offset_bars`, `leave`, `gaps`.
- Tam video: `out/kuyas/kuyas_full.mp4`.

## Ay Ata (2026-12-04)
- Yeni katmanlar: hilal (`08-hilal.png`, gökteki ayın üstüne oturtuldu), yıldız ve ay ışığı huzmeleri (`09-yildiz.png`), şehir ışıkları (`10-sehir-isik.png`, şehir katmanından: `notlar/ay-ata/sehir_isiklari.py`), asa/taç/kemer parlamaları (`11-parlama-*.png`, `notlar/ay-ata/parlamalari_yerlestir.py`).
- Alt friz kapaktan alındı, altına gölge (`07-ornament-duz.png`, `07-friz-golge.png`; `notlar/ay-ata/alt_friz_kapaktan.py`); kapaktan kesilen madalyon kutusu kaldırıldı. Madalyon ayrı katman (`07-madalyon.png`), tam güçte deseni görünecek kadar parlak.
- Efektler: halkalar ve yıldızlar çizimle (2 bar arayla), hilal/asa/kemer güç ve basla, taç yalnız tam güçte; tam güçte gök, bulut, şehir ve yıldızlar belirgin parlar. Binalar, bulutlar, yıldızlar sağa sola kayar.
- Küçük yıldız çemberlerinde `planets` denendi, çizgileri buğuladı; kaldırıldı.

## Karakterde atış yok (2026-12-04, kullanıcı)
- İkinci bir söze kadar tanrı figürlerinde kick/bas/nefes atışı yok (`accents.kick_glow` 0, figürde ve figür üstü parlamalarda `bass_glow` ve `breathe` yok). Ay Ata'dan kaldırıldı, tam video yeniden alındı.

## Yel Ana (2026-12-04)
- Ses: `7.Yel Ana.wav` (bitmiş hâli). Figür ve başlık kapağa/diğer tanrılara hizalandı: başlık harf boyu ~180 px, Erlik/Ay Ata/Kayra ile aynı hizada.
- Efektler: fırtına rüzgâr gibi kayar, şimşek sağdaki merkezden 8 barda bir çizilir (mavi uç), nehirler pırıldar; tam güçte hepsi belirgin parlar. Alt madalyon ayrı katman.
- Figür parlamaları (alın, küpe, kolye, kemer): `08-parlama-*.png`, GPT görselinden `notlar/yel-ana/parlamalari_yerlestir.py` ile; yalnız güçle, figürü izler. Küpe kısık.
- Tam video: `out/yel-ana/yel-ana_full.mp4`.

## Mergen (2026-12-04, beklemede)
- Bekleme: bitmiş Mergen WAV'ı gelene kadar durdu (kullanıcı). Şimdilik ham Suno çıktısı: `0.Claude Prompt outs/MYTHOS - 8. MERGEN HAN.wav`. Sırada: bitmiş sesle kareler/önizleme, sonra tam render.
- Figür parlamaları (miğfer taşı, ok ucu): `07-parlama-*.png`, `notlar/mergen/parlamalari_yerlestir.py`; yalnız güçle.
- Takımyıldız çemberi kendi elipsinde döner: `spin` hareketine `tilt` (0.75, pivot [833,385]); motor `_motion` daireye açıp döndürür, geri basar.
- Galaksi: yeni `galaxy` efekti (eğik disk kendi düzleminde döner; `tilt`, `axis`).
- Gezegenler: `planets` girişine `painted` (çizili yüzeyi döndürür) ve `surface` (düz yüzey haritasını küreye sarar; ışık resimden) eklendi. Sağ gezegen GPT haritasıyla (`08-gezegen-harita.png`). Disklerin yeri gezegenin üstüne tam oturmalı; 30 px kayınca dönüş görünmüyordu.
- Sol gezegenin önündeki ay ayrı katman (`01-gok-ay.png`, `notlar/mergen/ay_kes.py`); gök, ayı silinmiş kopyayı kullanır (`01-gok-aysiz.png`, `notlar/mergen/aysiz_gok.py`).

## Tulpar (2026-12-04)
- Ses: `9.Tulpar.wav` (bitmiş hâli). Tam video: `out/tulpar/tulpar_full.mp4`.
- Atta ve kanatlarda atış yok; at taşlarında parlama (alın, göğüs, kalça): `08-parlama-*.png`, `notlar/tulpar/parlamalari_yerlestir.py`.
- Kanatlar açılışta yoktan kökten uca çizilir (`draw.only_opening`, `opening.after` 2 sn, `opening.bars` 4). Kanat ışığı (`04-kanat-isik.png`, `notlar/tulpar/kanat_isigi.py`) pasajlarda 8 barda bir kökten uca yanar, 5 barda söner. Kanat ışığında `power.wake` olmamalı: uyanma kendi çizimini yapıp açılışı eziyordu (0:02'de hayalet kanat).
- Pusula çarkı ayrı katman (`02-pusula.png`, `notlar/tulpar/pusula_ayir.py`); her pasaj girişinde çeyrek tur döner (`spin.passage` 90, `passages` özelliği).
- Galaksi `galaxy` efektiyle döner; iri ön plan yıldızları sabit katmanda (`01-gok-yildiz.png`, `notlar/tulpar/galaksi_yildizlari.py`). Dönen alan kolların tamamını kapsamalı (iç kısım 0,72'ye kadar tam), yoksa dış kollar çift görünüyor.

## Asena (kapak 10, 2026-12-04)

- `series/gods/asena.json`: 8 katman (gök+ay, kurt takımyıldızı, bulutlar, manzara, savaşçı ruhu, Asena, başlık, ornament). Hepsi ilk denemede kabul; ChatGPT'deki tek sohbette istendi, sayfadan JS ile `Downloads/asena-*.png` olarak indirildi, `intake --map` ile alındı.
- `scenes/asena.json` Tulpar düzeninden elle yazıldı (`series scene` şablonu yerine): kurt `scale 0.75`, patiler tümseğe oturur; semboller üçe indi (davul, yıldız, güneş); takımyıldız ve ruh 8 barda bir çizilir; ornament Tulpar'daki gibi; karakterde atış yok.
- Kurdun kenarında yeşil zeminle karışmış camgöbeği hale vardı: `notlar/asena/kurt_yesil_temizle.py` (kaynak `06-asena-gpt.png`).
- Parça henüz taslak: `0.Claude Prompt outs/MYTHOS - 10. ASENA.wav` (7:59). Final WAV gelince tam render.
- Alt süs düzeltmesi: `titles.boxes` içindeki kapak madalyonu kaldırıldı (ornament katmanının madalyonuyla 15 px kaymış çift halka yapıyordu). Ornament ikiye ayrıldı: `ornament-ust` (üst amblemler) ve `ornament` (alt dal süsü, `origin [828,878]` → `target [836,895]`, harflerin altına iner).
- Parçada vokalli bir kısım var (yaklaşık 4:00–4:20); kullanıcı çıkaracak, final WAV gelince tam render.

## Kızağan Han (kapak 11, 2026-12-04)

- `series/gods/kizagan.json`: 7 katman (gök, şimşek, kurukafa, ordu, Kızağan, başlık, ornament); hepsi ilk denemede kabul, aynı ChatGPT sohbetinden.
- `scenes/kizagan.json` Asena düzeninden: figür `scale 0.82`, `origin [398,19]` → `target [454,108]` (kapağa şablon eşlemesiyle bulundu); kurukafa sağa 60 px kaydırıldı ve güçle uyanır (`wake`); şimşek 4 barda bir çizilir; kırmızı uç renkleri; karakterde atış yok.
- WAV yok: kareler ve önizleme geçici olarak Albastı taslağıyla (`MYTHOS - 12. ALBASTI - remix.wav`) alındı.
- Askerler ayrı katman (kullanıcı isteği): `04-ordu.png` yerine `04-zemin.png` (zemin, korlar, sancaklar; dumandaki yeşil `notlar/kizagan/zemin_yesil_temizle.py` ile temizlendi, kaynak `04-zemin-gpt.png`) ve `04-askerler.png`. Askerler iki katmanda: `askerler-sol` (`scale 0.84`, [333,488]→[330,478]) ve `askerler-sag` (`scale 0.83`, [1350,520]→[1237,515]); GPT sağ grubu kapaktakinden dışarıda çizmişti.
- Askerlere yürüyüş salınımı (kullanıcı isteği): yana 4 px (1,8 sn), adım zıplaması 3 px (0,9 sn), ayak noktasından 0,5° sallanma; sol ve sağ grup ters fazda.
- Kullanıcı geri bildirimi: askerlerin yürüyüşü kaldırıldı, yerine diğer videolardaki gibi yavaş süzülme (y 5 px / 19 sn, x 5 px / 47 sn). Figür yeniden alındı (sol el sapı kavramıyordu): `05-kizagan.png` yeni, eskisi `05-kizagan-ilk.png`; `scale 0.84`, [404,19]→[449,105]. Göz ve balta ışığı GPT'den yeni figür referans verilerek tek görselde alındı (`08-parlama-gpt.png`), `notlar/kizagan/parlamalari_ayir.py` ile `08-parlama-goz.png` ve `08-parlama-balta.png` (balta); figürle aynı ölçek, `follow: kizagan`, yalnız güç.
- Göz ışığı: GPT denemeleri (geniş, sonra badem biçimli `09-goz-gpt.png`) beğenilmedi; kullanıcı yuvarlak istedi. `09-goz.png` artık figürün kendi kırmızı göz noktalarından (822,124) ve (846,125) kodla üretiliyor: küçük sıcak çekirdek + dar kırmızı hale (`notlar/kizagan/parlamalari_ayir.py`). Balta ışığı aynı kaldı.
- Kullanıcı kararı: kırmızı göz ışığı tamamen kaldırıldı (`parlama-goz` sahnede yok; figürün kendi kırmızı gözleri kalır). Sancağın arkasında kalan davul sembolü de çıkarıldı.

## Albastı (kapak 12, 2026-12-05)

- Katmanlar: gök (sütunlar), rün halkası, kırmızı enerji damarları, tapınak (gölge figürler, kalkan, sunak, mumlar), ateş, Albastı, başlık, ornament. Renkler Kızağan'ınki gibi kırmızı.
- Halka yavaşça döner (240 sn'de bir tur, bölüm geçişinde 15°). Enerji damarları Tulpar'ın kanatları gibi açılır: başta yok, 2. saniyeden sonra merkezden 4 ölçüde çizilerek gelir; sonra 8 ölçüde bir yeniden çizilir.
- Figür üç kez alındı: ilk iki denemede uzattığı el altı parmaklı/doğal değildi. Sonunda figürün kendisi GPT'ye verilip yalnız el düzelttirildi (`06-albasti-gpt.png`); saçtaki yeşil zemin lekeleri `notlar/albasti/yesil_temizle.py` ile temizlenir. Eskiler: `06-albasti-ilk.png`, `06-albasti-2.png`.
- WAV yok: kareler ve önizleme `MYTHOS - 12. ALBASTI - remix.wav` taslağıyla. Bitmiş WAV gelince tam render.

## 2026-12-14: Erlik ve Tengri düzeltmeleri (kullanıcı isteği)

- **Erlik alt süsü:** `ornament-friz` sakin yerlerde kayboluyor, yalnız kara `madalyon-zemin` diski kalıyordu. Neden: `power.wake 0.9` (yalnız güçlüyken çiziliyor). `wake` kaldırıldı, `faint` 0.15 → 0.7. `unveil` duruyor.
- **ERLİK:** I'ya Tengri'deki gibi halkalı nokta. `05-baslik-noktali.png` (`notlar/erlik/baslik_noktali.py`); `05-baslik.png` duruyor.
- **Erlik kılıcı:** yeşil çizgiler bıçağın iki keskin kenarının ışığı, ortadaki sütun rün yazısı. Siyah noktalar ve kopukluklar "kapak eksi sönük taht" farkından geliyordu; kenarlar ölçülen merkez çizgisi boyunca yeniden çizildi, rün delikleri ve benekler temizlendi (`notlar/erlik/kilic_temizle.py`, ilk hali `art/kaynak/erlik/15-isik-kilic-noktali.png`).
- **TENGRİ:** ad kalınlaştı ve parladı (`12-baslik-guclu.png`, `notlar/tengri_baslik_guclu.py`), arkasına `shadow 0.75`. `MYTHOS TRANCE` aynı. Sakin karede patlayan piksel %5,4 → %6,8 (sınır %5; eski hali de üstündeydi).
- Yeni başlık katmanı `series scene --force` ile sahne yeniden yazılırsa kaybolur; sahne JSON'undaki dosya adlarına bakılmalı.
- Eski videolar `out/<tanrı>/<tanrı>_full_eski_2026-12-12.mp4`. Önce/sonra kesitleri `out/kontrol/once-sonra_*.png`.

## 2026-12-14: Tengri 2.5D denemesi (kullanıcı: derinlik, ince/kalın çizgi, zengin renk)

- Ayrı sahne `scenes/tengri_derin.json`; `tengri.json` ve tam videolar aynı. Kullanıcı bu yolu seçti.
- Semboller: `style: fine` (yayvan uçlu kalem, 2–8 sprite px), `palette` (merkez→kenar iki renk), `depth` (perspektifle dönen, yaklaşıp uzaklaşan diskler).
- Kamera: sahnede `camera` (centre, sway, dolly, period 28 sn = 16 bar), katmanda `effects.depth` (0 ekrana sabit). Düz katmanlar bükülmez, yalnız kayar/büyür.
- Önizlemeler: `out/tengri/tengri_derin_preview.mp4` (176–196 sn), `tengri_short_derin.mp4` (`tengri_dikey.py --derin --video`; şaman tepeye oturtuldu, eski Short'ta havada).
- Boyalı çizgiler (nebula, göz, süsler) değişmedi.
- Karar (kullanıcı): **2.5D sürümüyle devam**. Boyalı çizgi/renk denemesi seçilmedi, dosyaları Geri Dönüşüm Kutusu'nda. Tam 2.5D video henüz alınmadı.
- Z halkası denemesi `scenes/tengri_halka.json` (semboller gözün çevresinde eğik halkada, `ring` ayarı; yakın yarı gözün önünden geçer). Yalnız kare alındı, onay bekliyor.
- Sembol cisimleri `scenes/tengri_cisim.json` (`visualizer/solids.py`): semboller düz → küre → çokyüzlü (küp, sekizyüzlü, yirmiyüzlü, onikiyüzlü) 21 sn'de dönüşür. Halka formasyonu istenmedi; ileride yalnız bazı anlarda sembollerin böyle dizilmesi istenebilir. Çizim yavaş (~3 kare/sn, tam video ~1 saat). Önizleme `out/tengri/tengri_cisim_preview.mp4`, onay bekliyor.
- Cisimler sabit, kendine ait yerde döner: parça boyunca (1,5 sn aralıkla) birbirine değme yok, başlık/süs/göz/şaman örtmüyor, nebulanın beyaz yerinden uzak (yalnız 16. sembol kısmen). Kamera hepsinde aynı derinlik (0,42). Çizgilerin arkasında dar gölge (`backing`). Kural (kullanıcı): şekiller hareket ederken birbiriyle kesişmez, bir şeyin arkasında kalmaz. Okunurluk sorusu açık.
- Özel anlar (`events`, tengri_cisim.json): 4 madalyon büyüyüp parlar ve söner, diğerleri önce söner; bölüm biterken hepsi 7 sn'de geri gelir. Alçak: 105,3–112,3 · 168–182,4 · 238–294,5. Yüksek: 322,6–336,6 · 364,6–378,6 (kullanıcı onayladı). Önizleme `out/tengri/tengri_cisim_an.mp4` (162–192 sn).
