# v2 notları: alt motif denemesi

> Geçmiş kaydı. Burada adı geçen videolar 1 Aralık 2026'da Çöp Kutusu'na taşındı; kalan görsel ve betikler `visualizer/out/arsiv/` altında. Güncel durum: [durum](../durum.md).

Tarih: 1 Aralık 2026.

## Seçilen yol

Remotion'a geçilmiyor. Mevcut motor korunuyor; alt motif ve semboller kodla çizilecek. Seri için tanrı başına yaklaşık 5 katmanlık bir görsel şablonu önerildi (henüz onaylanmadı).

## Deneme

- Video: `visualizer/out/v2-deneme/motif_deneme.mp4` (parçanın 176,4. saniyesinden 10 sn; ana bölüm 182,4'te giriyor).
- Betik: `visualizer/out/v2-deneme/motif_spike.py` (`stills` veya `video`). Geçici deneme kodu: git dışında, testi yok, ana motora eklenmedi. Mutlak yollar içerir.
- İçerik: göz boncuğundan iki yana çizilen kilim motifleri (koçboynuzu, göz, hayat ağacı, kurt ağzı), her kick'te dışa akan ışık, frekansa göre büyüyen motifler, ince frekans çizgileri. Eski alt süs kaldırıldı.

## Geri bildirim

- "Çok güzel."
- Renkler fazla alacalı bulacalı.

## İkinci deneme: sade renkler

Video: `visualizer/out/v2-deneme/motif_deneme_2.mp4` (ilk video karşılaştırma için duruyor). Onay bekliyor.

| Bölüm | Ana renk (motifler, boncuk halkası) | Vurgu (bağlantı çizgileri, frekans çizgileri) |
|---|---|---|
| Sakin (ara bölüm) | mor `(110, 88, 220)` | koyu mavi-mor `(72, 70, 175)` |
| Ana bölüm | buz mavisi `(90, 165, 255)` | mor `(140, 105, 240)` |

Kick ışığı iki bölümde de beyaza yakın `(225, 235, 255)`. Renk yalnızca bölüm değişiminde (0,9 sn geçişle) değişiyor; x boyunca renk akışı kaldırıldı, akış hissini parlaklık dalgası ve kick ışığı veriyor.

## Üçüncü deneme: halkasız göz, 8 barlık renk dönüşü

Geri bildirim: gözden yayılan halka olmasın; renkler her 8 barda mora ve tekrar buz mavisine dönsün.

Video: `visualizer/out/v2-deneme/motif_deneme_3.mp4` (176,4. saniyeden 37 sn; telefon kopyası `motif_deneme_3_telefon.mp4`). Ana bölüm 6. saniyede buz mavisiyle girer, 20. saniyede mor, 34. saniyede yine buz mavisi. Halka yalnızca deneme betiğinde kapatıldı; motora planla girecek.

## Sona bırakılan renk işi (geri dönülecek)

Üçüncü deneme izlenince:

- Alt görselleştiricideki renk geçişi daha yumuşak olmalı; şu an "bekleyip bir anda geçiyor gibi" (14 sn sabit, 0,9 sn geçiş).
- Buz mavisi tek başına yeterince estetik durmuyor; morla karışık, gradyanlı bir renk denenebilir.
- Şart: render'ı çok yormayacaksa.

Denenecek fikirler (henüz konuşulmadı): geçişi 1–2 bara yaymak veya renkleri sürekli yavaşça kaydırmak; boncuktan uca mavi-mor gradyan; buz mavisini mora yaklaştırmak. Diğer v2 işleri bittikten sonra ele alınacak.

## Motora eklendi

[Tasarım](../../../docs/superpowers/specs/2026-12-01-tengri-v2-design.md) ve [plan](../../../docs/superpowers/plans/2026-12-01-tengri-v2.md) uygulandı: renk saati, katman başına ton kayması, alt motif, çizilen semboller, halkasız göz. 126 test geçiyor. Commit edilmedi.

Deneme: `visualizer/out/v2-deneme/tengri_v2_deneme.mp4` (176,4. saniyeden 37 sn; telefon kopyası `_telefon`). `motif_deneme*` dosyaları ve `motif_spike.py` eski atılacak denemedir.

| Ölçüm (1920×1080, kodlama dahil) | Değer |
|---|---|
| Çizim hızı | yaklaşık 22 kare/sn (v1: 48) |
| Tahmini tam parça | yaklaşık 10 dk (v1: 4,5 dk) |

Yavaşlamanın kaynağı işlemcide çizilen alt motif (kare başına yaklaşık 20 ms). Gradyan renk eklenirken bu süre izlenmeli.

### Uygulama sırasında verilen kararlar

- Commit edilmedi (istenmedi).
- Belge onayı, sesle yazılmış "belki onaylıyorum" ve "sen devam et" sözünden okundu.
- Semboller ilk denemede çok parlaktı; hale kısıldı, katman opaklığı 0,72, ölçek 1,1 yapıldı.
- Harfler çarklardan 3 piksel kalın çiziliyor.
- Alt motif boyalı yazıların ve boncuğun üstünü karartmıyor, ışık da düşürmüyor.
- İnceleme ayrı bir ajanla değil, yazanın kendisi tarafından yapıldı.

### Ertelenen küçük kusurlar

- Kapanış karartması alt motife uygulanmıyor; motif o sırada geri çekiliyor.
- Sahne ayarında `shape` yazılmayan sembol anlaşılır hata vermiyor.
- Sembol testleri koddan önce kırmızı görülmeden çalıştırıldı.
- İlk bölümden önceki 49 saniyede alt kısımda yalnız boncuk var (tasarım böyle; izlenince karar verilecek).

## Renk geçişi ve gradyan

v2 videosu beğenildi ("Çok güzel oldu"). Ardından sona bırakılan renk işi yapıldı:

- Renk artık sabit kalmıyor; bölüm boyunca durmadan kayıyor.
- Alt motifte boncuktan uca buz mavisi–mor gradyan var; her 8 barda iki uç yer değiştiriyor.
- İlk denemede iki renk geçişin ortasında tek lavantaya karışıyordu; gradyan motif boyunca kayacak şekilde değiştirildi.
- Video: `visualizer/out/v2-deneme/tengri_v2_deneme_2.mp4`. 128 test geçiyor. Çizim hızı yaklaşık 20 kare/sn (gradyandan önce 22).

## Dönen semboller

Çarklar dişli gibi duruyor ve alt motifin diline uymuyor. Öneri: 10 çark yerine koçboynuzu, çarkıfelek, sekiz köşeli yıldız, göz, hayat ağacı, kurt ağzı, davul, güneş, üçlü sarmal ve çengelli madalyonlar. Taslak: `visualizer/out/v2-deneme/carklar_taslak.png` (betik: `madalyon_taslak.py`, atılacak kod). Desenler kendi çizimimizdir, tarihî örneklerin kopyası değildir.

Onaylandı ("Koy") ve motora eklendi; çark çizimi kaldırıldı. Hayat ağacı küçük boyda sıkışmasın diye sadeleştirildi. Video: `visualizer/out/v2-deneme/tengri_v2_deneme_3.mp4`. 129 test geçiyor.

## Neon pulse

İstek: alttaki pulse yalnız beyaz olmasın; neon mor, turkuaz gibi bir döngü olsun. Turkuaz → mavi → mor → mavi döngüsü 4 bar sürüyor, her vuruş kendi barının rengini taşıyor (komşu vuruşlar yakın renkte kalsın diye). Beyaz tepe iyice kısıldı. Video: `visualizer/out/v2-deneme/tengri_v2_deneme_4.mp4`. 131 test geçiyor. Onay bekliyor.

## Renkli semboller

Üç seçenek içinden (A beyaz çizgi, B gradyan, C gradyan + kick'te neon) C onaylandı ("olur") ve motora eklendi. Çizgi artık beyaz değil. Göz katmanı sembollerin önünde olduğu için gözün sağındaki iki madalyonda neon daha soluk görünür. Video: `visualizer/out/v2-deneme/tengri_v2_deneme_5.mp4`. 134 test geçiyor.

## Sembollerde pulse yok, 8 barda hızlanma

İzlenince: dönen motiflerde pulse olmasın; 8 barların sonunda dönüş bir anlığına hızlansın; yalnızca hafif gradyan geçişi ve şimdiki süzülme kalsın. Kick'teki neon renk ve v1'den gelen kick parlaması kaldırıldı. Hızlanma 4 kat (`surge: 4`); ölçülen dönüş 28°/sn'den 112°/sn'ye çıkıp 2 sn içinde geri iniyor. Alt motifin neon pulse'ı aynen duruyor. Video: `visualizer/out/v2-deneme/tengri_v2_deneme_6.mp4`. 137 test geçiyor.

## Tam video

Kullanıcı "ikinci bir komuta kadar her şeyi yap" dedi (push, satın alma, şart kabulü, hesap ayarı ve dosya silme hariç). v2 commit edildi ve tam parça çizildi.

- `visualizer/out/tengri_v2_tam_2.mp4`: 7:00, 1080p, 30 fps, sesli; çözme hatası yok. **Güncel dosya budur.**
- `visualizer/out/tengri_v2_tam.mp4`: ilk çizim; boncuğun boyalı halkası kare biçiminde kesik. Silinmedi.
- Düzeltme: yazı bölgesi artık daire de olabiliyor; motifin boncuk halkaları boyalı halkanın dışına alındı.
- Video hareketli izlenmedi; kontrol tek tek karelerden yapıldı.

## Sıradaki adımlar

1. Tam videoyu izle.
2. Beğenilirse dal birleştirme ve yayın (kullanıcı isteyince).
3. Kayra Han: [seri otomasyonu](../seri-otomasyonu.md).
