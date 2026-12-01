# Tengri: katmanlı canlı sahne

Önceki [tek görsel tasarımının](2026-12-01-tengri-visualizer-design.md) yerini alır. O tasarımın denemesi izlendi: göz pulse'ı ve alt çizgiler beğenildi, arkadaki dalgalanma beğenilmedi, görüntü yeterince canlı bulunmadı.

## Amaç

Resim canlı, yaşayan bir dünya gibi olmalı. Referans: Astrix, "Deep Jungle Walk" videosundaki He.art kapağı. Orada kenar zemini neredeyse sabit; canlılık tek tek öğelerin kendi hareketinden geliyor. Burada da her öğe ayrı oynayacak, semboller dönecek, dağlar hareket edecek. 6–10 saniyelik döngüler kabul edilebilir.

## Ekranda ne olacak

Arkadan öne katmanlar:

| Katman | Kaynak | Sürekli hareket | Müzikle |
| --- | --- | --- | --- |
| Gökyüzü | yeni görsel | çok yavaş dönüş, yıldız kırpışması | enerjiyle parlaklık |
| Nebula kolları (sol, sağ) | yeni görsel | kendi ekseninde salınım, kol boyunca akan ışık | bass ile parlama |
| Semboller | mevcut görselden sökülür | çarklar döner, rünler kendi ekseninde çevrilir, hafif süzülür | kick ile ışır, enerjiyle hızlanır |
| Göz ve ışık dantelası | yeni görsel | nefes alır, iris döner, sakin bölümlerde ara sıra kırpar (kapalı göz görseli varsa) | kick pulse'ı ve halka (mevcut) |
| Uzak, orta, ön dağlar | yeni görseller | farklı hız ve miktarda derinlik salınımı, aralarında akan sis | bass ile hafif kabarma |
| Bulutlar | yeni görsel | yatay süzülme | — |
| Nehir | orta dağ katmanında | akıntı | enerjiyle ışıltı |
| Tepe ve şaman | yeni görseller | pelerin ve saçaklar rüzgarda dalgalanır | asa ışığı kick ile |
| Kartal | yeni görsel (kanat pozları) | arada bir göğü geçer | geçişler aralara denk gelir |
| Uçuşan ışıklar | kodla üretilir | yükselip süzülür | enerjiyle çoğalır |
| Yazılar ve alt süs | mevcut görselden sökülür | sabit | alt frekans çizgileri (mevcut) |

Döngü süreleri birbirinden farklı seçilir; bütün sahne aynı anda başa dönmez.

**Dağların hareketi (önerim):** kamera hafifçe nefes alıyormuş gibi, sıralar farklı miktarda kayar ve büyüyüp küçülür; aralarından sis geçer. Sürekli ileri uçuş bu tasarımda yok: sonsuz arazi görseli gerektirir.

## Hedefler

- 1920×1080, 30 fps, H.264 ve parçanın sesi, 7 dakika.
- Tabloda adı geçen her öğenin hareketi normal izleme boyutunda fark edilir.
- Yazılar yerinde, net ve her karede aynı.
- Aynı girdi aynı videoyu üretir.
- Katman listesi sahne ayar dosyasındadır; başka tanrı için motor değişmez.
- Tam render'dan önce 20 saniyelik deneme izlenip onaylanır.

## Olmaması gerekenler

- Bütün resmi bükerek yapılan dalgalanma.
- Gözün, figürün veya yazıların şeklinin bozulması.
- Katman kenarlarında yeşil ya da siyah saçak, "kağıttan kesilmiş" görüntü.
- Kolay fark edilen döngü tekrarı.
- Tüm ekranın vuruşlarla çakması.

## Kapsam dışı

Diğer tanrılar, gerçek 3D arazi ve ileri uçuş, arayüz, YouTube'a yükleme, dikey sürüm.

## Kısıtlar

- Yeni görselleri kullanıcı üretir. Mevcut kapağın dosya bilgisi OpenAI `gpt-image` ile üretildiğini gösteriyor; talimatlar [katman talimatlarında](../../../visualizer/katman-talimatlari.md).
- Görseller `docs/thumbnails-feeling/tengri-katmanlar/` altında durur, git dışında kalır.
- Işıklı katmanlar düz siyah, katı nesneler düz yeşil zeminde istenir; zemin kodla ayıklanır.
- Katmanların piksel hizası gerekmez: konum ve ölçek ayar dosyasında verilir.
- Mevcut ses analizi, render komutu, kick pulse'ı ve frekans çizgileri korunur. Nebula bükmesi ve eski sis maskesi kalkar.

## Yaklaşımlar

| Yol | Artı | Eksi | Karar |
| --- | --- | --- | --- |
| A. Katmanlı canlı resim | Referanstaki mantık; göz ve yazılar bozulmaz; müziğe bağlanır | Yeni görsel ve öğe öğe canlandırma | **Seçildi** (kullanıcı) |
| B. Yapay zeka video döngüsü | Dağ ve bulutta organik hareket beklenir | Şekil bozulması riski, olası ücret, denenmedi | Elendi |
| C. Karma (A + dağ ve bulutta B) | İkisinin güçlü yanları | İki iş, parçaları uydurma | Elendi |
| D. Blender ile 3D | Gerçek derinlik | Resim hissinden uzaklaşır | Elendi |

## Risk ve sıra

En büyük risk, üretilen katmanların kapağın tarzını ve ışığını tutturamaması. Bu yüzden önce iki deneme katmanı (gökyüzü, orta dağ) üretilip ayıklama ve görünüm kontrol edilir; sonra kalanlar istenir. Bir katman tutmazsa talimat düzeltilir ya da o öğe mevcut görselden sökülür.

Sembol sökme denendi: 16 sembol kaldırılıp döndürülebildi. Diğer hareketler henüz denenmedi.

## Tamam sayılma ölçütü

- Ayıklanan katmanlarda büyütülmüş kontrolde zemin rengi saçağı görünmez.
- Her hareketli katman, birkaç saniye arayla alınan karelerde ölçülebilir biçimde değişir.
- Yazı pikselleri kareler arasında değişmez.
- 20 saniyelik denemeyi onaylarsın; render süresi o sırada ölçülür.

## Uygulayana bırakılanlar

Zemin ayıklama yöntemi, katman birleştirme, hareketlerin sayısal ayarları ve süreleri, ayar dosyasının biçimi.
