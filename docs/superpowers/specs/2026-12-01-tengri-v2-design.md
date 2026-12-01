# Tengri v2: renk akışı, çizilen semboller, alt motif

[Katmanlı canlı sahne tasarımının](2026-12-01-tengri-living-scene-design.md) üstüne gelir. Burada yazmayan her şey o tasarımdaki gibi kalır.

## Amaç

Birinci sürümde sahne canlandı; semboller ve alt görselleştirici zayıf kaldı, renk hiç değişmedi. v2'de renk müziğin bölümleriyle birlikte değişecek (mavi-mor mantığı bozulmadan), semboller sağlamlaşacak, alta çizgi çizgi çizilen ve ritmi veren bir motif gelecek.

Deneme videosu: `visualizer/out/v2-deneme/motif_deneme_3.mp4` (git dışında). Alt motif, renk dönüşü ve halkasız göz orada görülüyor. Arka plan renk akışı ve yeni semboller henüz denenmedi.

## Bölümler ve renk saati

Renk, sembol halesi ve alt motif aynı saate bağlanır.

- **Ana bölüm:** yüksek sesli kick dizisi. 3 vuruştan uzun boşluk bölümü bitirir. 4 bardan kısa dizi bölüm sayılmaz.
- **Kayma:** her bölüm boncukta buz mavisiyle girer; renk durmadan kayar, 8 bar sonra boncukta mor, 16 bar sonra yine buz mavisidir.
- **Gradyan:** alt motifte boncuktan uca öbür renge geçilir; her 8 barda iki uç yer değiştirmiş olur.
- **Ara bölüm:** bölüm olmayan her yer (giriş ve kapanış dahil) koyu mor.
- 8 bar, bölümün ilk kick'inden sayılır. Tengri 137 BPM, 8 bar 14,0 sn.

Tengri'de beklenen bölümler ve geçişler (saniye, ±0,1):

| Bölüm | Geçişler |
| --- | --- |
| 56,3 – 105,3 | 70,3 · 84,3 · 98,3 |
| 112,3 – 168,0 | 126,4 · 140,4 · 154,4 |
| 182,4 – 238,0 | 196,4 · 210,4 · 224,5 |
| 294,5 – 404,4 | 308,5 · 322,6 · 336,6 · 350,6 · 364,6 · 378,6 · 392,6 |

| Renk | Değer |
| --- | --- |
| Buz mavisi | `(110, 150, 255)` |
| Mor | `(175, 105, 250)` |
| Ara bölüm (boncukta, uçta) | `(110, 88, 220)`, `(72, 70, 175)` |

Kick ışığı neon renklidir: turkuaz `(40, 240, 220)` → mavi `(80, 150, 255)` → mor `(205, 90, 255)` → mavi döngüsü 4 bar sürer ve her bölümde turkuazla başlar; her vuruş kendi barının rengini taşır, yalnızca tepe noktası hafif beyazlar. Boncuğun dış halkası da o rengi alır. (İlk denemedeki beyaza yakın ışığın yerine, kullanıcı isteği.) Bölüme giriş 0,9 sn, çıkış 1 bar sürer. İkinci denemedeki "sabit kalıp bir anda geçme" beğenilmediği için kayma sürekli yapıldı.

## Arka plan renk akışı

- Buz mavisi bölümlerde resim kendi renginde kalır.
- Mor bölümlerde renk tonu mora doğru yaklaşık 25° kayar; ara bölümlerde yaklaşık 12°.
- Parlaklık korunur; yalnızca ton kayar. Boncuktaki renkle birlikte durmadan değişir.
- Her katmanın kayma payı ayar dosyasında verilir. Başlangıç: gök, nebulalar, göz, bulutlar tam; dağlar yarım; tepe, şaman, kartal ve yazılar hiç.
- Açı ve paylar deneme videosunda ayarlanır.

## Semboller

Kapaktan sökülen soluk semboller kalkar; aynı 16 yerde kodla çizilen semboller gelir.

- **10 madalyon:** koçboynuzu, çarkıfelek, sekiz köşeli yıldız, göz, hayat ağacı, kurt ağzı, davul, güneş, üçlü sarmal, çengelli. Alt motifin dilinde kendi çizimlerimiz; tarihî örneklerin kopyası değil. Bugünkü gibi dönerler. İlk denemedeki dişli benzeri çarkların yerini aldı (kullanıcı onayı).
- **6 Göktürk harfi:** "Kök Teŋri" (𐰚𐰇𐰚 𐱅𐰭𐰼𐰃) yazısındaki altı farklı harf. Bugünkü gibi kendi ekseninde çevrilirler. Harf biçimleri Unicode "Old Turkic" tablosuyla karşılaştırılır.
- Kesintisiz çizgi ve hale renklidir: alt motifin gradyanı gözden dışa doğru (en yakın sembol boncuktaki, en uzak olan uçtaki renk). Kick'e hiç tepki vermez: ne renk ne parlaklık atışı (kullanıcı isteği). 1080p'de en ince çizgi 2 piksel; telefonda seçilir.
- Süzülme ve enerjiyle hızlanma korunur; kick ile ışıma kalktı.
- Ana bölümde her 8 barın sonunda dönüş (çarkların dönmesi ve harflerin çevrilmesi) kısa bir an o anki hızının 4 katına çıkar: son 2 vuruşta hızlanır, 1 barda eski hızına iner.
- Katman sırası aynı: nebulaların önünde, gözün arkasında.

## Alt motif

Onaylanan denemedeki gibi:

- Boyalı alt süs kalkar, ortadaki göz boncuğu kalır.
- Boncuktan iki yana aynalı beşer motif: koçboynuzu, göz, hayat ağacı, kurt ağzı, koçboynuzu; aralarında bağlantı çizgileri.
- Her kick'te boncuktan dışa akan ışık; motifler kendi frekans bandıyla büyür; arkada ince frekans çizgileri; boncukta kick halkası; zemin hafif karartılır.
- Motifler, bağlantılar ve frekans çizgileri gradyanın o noktadaki rengini alır; bağlantılar biraz daha sönük.
- Eski frekans çizgileri kalkar.

Tüm parça boyunca (denemede yalnızca bir giriş vardı):

- İlk bölümden önce alt kısım boştur. Motif, bölüm girişinden önceki 4 barda boncuktan dışa çizilir ve girişte tamamlanır.
- Bölüm bitince motif ara renkte durur. Sonraki girişten önce 1 barda söner ve yeniden çizilir. Ara kısaysa çizim, sönmeden kalan süreye sığar.
- Son bölümden sonra çizgiler 8 barda boncuğa doğru geri çekilir.

## Göz

Gözden yayılan halka kalkar. İrisin kick ile parlaması, dönmesi, göz kırpma ve asa ışığı kalır.

## Hedefler

- 1920×1080, 30 fps, 7 dakika; aynı girdi aynı videoyu üretir; önizleme tam render'ın aynı parçasıdır.
- Renkler, motif listesi ve sembol yerleri sahne ayar dosyasındadır; başka tanrı için motor değişmez.
- Yazılar her karede aynı; renk kayması onlara dokunmaz.
- Tam render'dan önce en az iki renk dönüşü ve bir bölüm girişi içeren deneme izlenip onaylanır.

## Olmaması gerekenler

- Alacalı görünüm: aynı anda buz mavisi–mor gradyanı ve o barın tek pulse rengi dışında renk.
- Mavi-mor dışına çıkan renk (turkuaz yalnızca alt motifin kick ışığında).
- Tüm ekranın vuruşla çakması veya renk geçişinde sıçrama.
- Gözden yayılan halka.

## Kapsam dışı

Diğer tanrılar ve 5 katmanlık görsel şablonu, yeni görsel üretimi, Remotion, birinci sürümden ertelenen küçük kusurlar, YouTube'a yükleme.

## Kısıtlar

Yeni paket kurulmaz. Site dosyalarına dokunulmaz. Görseller `art/` altında ve git dışında; çıktılar `visualizer/out/` altında. Kayda giren dosyalarda kişisel mutlak yol olmaz.

## Yaklaşımlar

| Konu | Yollar | Karar |
| --- | --- | --- |
| Motor | Kendi motorumuz · Remotion (seri için yeniden yazım) | Kendi motor (kullanıcı) |
| Arka plan rengi | Tüm kareye tek ton kaydırma (basit, her şey birlikte boyanır) · katman başına pay · ikinci renkte yeni görseller (her tanrı için ek iş) | Katman başına pay (öneri) |
| Semboller | Sökülenleri kalınlaştırma (grenli kalır) · kodla çizim (net, renge uyar) · yapay zekadan yeni görsel (hizalama ve seri işi) | Kodla çizim (kullanıcı) |

## Onayına sunulan kendi kararlarım

Göktürk harfleri, arka plan açıları ve katman payları, motifin parça boyunca çizilip sönme düzeni, irisin ve asanın ışığının kalması.

## Uygulayana bırakılanlar

Çizim ve parlama yöntemi, ton kaydırmanın hesabı, madalyonların ayrıntıları, ayar dosyasının biçimi, sayısal ince ayarlar. Deneme betiği atılacak koddur; motor testle yeniden yazılır.
