# Erlik: kapağa sadık katmanlar (GPT istekleri, 2026-12-03)

Neden: ilk katmanlar (series/gods/erlik.json) kapağa bakılarak yeniden boyandı; ordu, sancaklar,
binaların yerleri ve şimşekler kayboldu. Yeni istekler kapağın birebir aynısını, parça parça ister.
Sohbet: tek ChatGPT konuşması (chatgpt.com/c/6b1034a4-cd78-83eb-a36c-e4771bf0db47), kapak ekli.

Kurallar (her istekte): kapakla aynı 16:9 kadraj, aynı yer/boyut/poz/doku; hiçbir yazı yok
("MYTHOS TRANCE", "ERLIK", ornament, kenar rün sütunları); yazılar tüm tanrılara tek kaynaktan.
Aynen kalanlar: gök + bulut kafatası (01-gok*), kenar rün sütunları ve üst süsler (06-ornament), friz (08-friz).

| # | Katman | İstek özeti | Zemin |
|---|---|---|---|
| 1 | taht-sonuk | Erlik tahtında, kılıç ve rünler sönük (koyu kazıma), gözler sönük, tahtın altı tamamlanmış | #00FF00 |
| 2 | taht-parlak | 1 ile birebir aynı kadraj; kılıç kenarları, rünleri, gözler, kemer kafatası gözleri, taht rünleri parlıyor | #00FF00 |
| 3 | ordu | sağdaki ve soldaki bütün ghoul ordusu, taşıdıkları sancaklar, parlayan gözleri, altlarındaki zemin | #00FF00 |
| 4 | kale | arka plandaki bütün binalar, kuleler, zincirler, mangallar, yeşil pencereler; ghoul yok; arkası kapalı kısımlar tamamlanmış | #00FF00 |
| 5 | simsek | yalnız gökteki yeşil şimşekler, aynı yer ve dallanma | #000000 |

1 ile 2'nin farkı kılıç ve göz ışığını temiz ayrı bir katman olarak verir.

## Sancak (kod amblemlerinin yerine)

| # | Katman | İstek özeti | Zemin |
|---|---|---|---|
| 6 | 20-sancak-ham | tahtın arkasına asılacak geniş sancak; frizin çizgi dili; ortada üçlü sarmal, solda kam davulu, sağda kurt ağzı; kapak + friz ekli | #FF00FF |

İlk sonuçta davul "rüya kapanı"na (tüylü, Kızılderili motifi) benzedi; Türk motifi değil.
Düzeltme (20-sancak-ham-2): yalnız sol simge, tüysüz Altay kam davulu (üstte güneş ve ay, ortada ufuk çizgisi, altta boynuzlu figür ve dalgalar); geri kalan aynı.

Geniş sancak sığmadı (başın üstünde boşluk yok; tahtın arkasında geniş hali gökteki kafatasını kapatıyor).
| 7 | 21-sancaklar-ham | iki dar dikey sancak, aynı stil: solda kam davulu, sağda kurt ağzı | #FF00FF |
Kesim: `sancak.py`deki `kes()`; 21-sancak-sol/sag.png olarak ikiye ayrıldı, sahnede tahtın iki yanında (scale 0.38).

Sonuç: sancaklar (20-, 21-) kaldırıldı; kullanıcı istemedi. Erlik'te amblem de sancak da yok.
