# Yeni oturum istemi: Yunan cildi, kalan tanrılar (2026-12-06)

Bu istemi yeni bir oturuma yapıştır. Önce `visualizer/notlar/handoff.md`, `visualizer/notlar/yunan-cildi.md` ve `visualizer/notlar/yunan-suno.md` oku.

```text
Mythos Trance görselleştirici, Yunan cildi. Zeus ve Poseidon sahneleri hazır (visualizer/scenes/zeus.json, poseidon.json). Sıradaki tanrılar: Hera, Athena, Apollon, Artemis, Ares, Aphrodite, Hermes, Hephaistos, Demeter, Dionysos, Hades. Hepsinin Suno parçaları üretildi (her biri iki versiyon).

Görev 1, görseller (önce bu): her tanrı için kapak ve katmanlar. Cilt için tek ChatGPT sohbeti: https://chatgpt.com/c/6b13ea00-0528-83eb-80b9-3341ac3d075a (Claude in Chrome ile). Poseidon'daki yolu izle: referans olarak Zeus ya da Poseidon kapağı, tanrı kendi renk paletinde; sonra figürü katmanlara böl (kuru figür; mercan benzeri süs katmanı; ıslaklık, parlak vurgu katmanı; efekt katmanları). "Yalnız şu parça" istemi çoğu zaman figürü yeniden çizdiriyor: kuru figürü GPT'ye yeniden çizdirirsen gözleri ve boşlukları orijinalden düzelt. Ham dosyalar art/kaynak/<tanrı>/, katmanlar art/katmanlar/<tanrı>/. art/ gitignore'da.

Görev 2, sahne (görseller bitince, tanrı tanrı): Suno'dan parçayı indir (indirme için kullanıcıdan izin iste: dosya adı, kaynak, boyut), sahneyi kur: arka plan, figür, hale (enerjiyle renk değiştiren, screen blend), üst ornamentler, "MYTHOS TRANCE" başlığı (rengi tanrıya göre sabit), alt labirent ornament (çizim ucu renkleri tanrıya göre). Her sahneden sonra yalnız bir still gönder. Ayrıntıları ertesi hafta konuşulacak.

Kurallar: Türkçe ve kısa cevap; kullanıcı sesle yazıyor, kelimeler yanlış duyulabilir. Commit yalnız istenince, push yok, atıf satırı yok. Yeni test yazma, ama var olanları çalıştır (python -m unittest discover -s visualizer/tests -t .). Tam render yalnız bitmiş WAV ile. index.html, style.css, script.js'e dokunma. Resmi bozan (bükülen) efekt yok, figürde vuruşa bağlı nabız yok. Opaklık parlaklık değildir: karartmak için gain/glow kullan. Kalıcı silme yok, Geri Dönüşüm Kutusu. Telefon kopyaları 720p. Suno stil metninde sanatçı adı geçemez (örneğin "swift"). Tanrı ismi yazılmaz, başlık cilt boyunca sabit.
```
