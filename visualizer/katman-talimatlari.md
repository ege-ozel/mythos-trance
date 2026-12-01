# Tengri katman görselleri: üretim talimatları

Kapağı ürettiğin araçta (dosya bilgisine göre OpenAI görsel üreticisi, ChatGPT gibi) her katmanı ayrı ayrı üret.

## Nasıl yapılır

1. Her istekte `1.1.1Tengri.png` dosyasını referans olarak ekle.
2. Aşağıdaki **ortak metni** yaz, altına o katmanın metnini ekle.
3. Yatay (16:9 ya da en geniş yatay) boyut seç.
4. İndirdiğin dosyayı `docs/thumbnails-feeling/tengri-katmanlar/` klasörüne tablodaki adla kaydet. Kırpma, yeniden boyutlandırma veya ekran görüntüsü alma.

**Ortak metin**

```text
Use the attached image as the exact reference for art style, color palette, lighting and level of detail. Create ONE separate animation layer from this artwork. No text, no letters, no logo, no frame, no border, no watermark. Show only what is described below and nothing else.
```

## Önce bu ikisi (deneme)

Bu ikisini üretip bana haber ver; kontrol etmeden diğerlerine geçme.

### `01-gok.png`

```text
Layer: the sky only. Deep dark blue and violet cosmic background with faint nebula haze, fine stars and star dust, filling the entire image edge to edge. Remove the eye, the large bright nebula arms, all symbols and runes, the mountains, clouds, the figure and the titles. Calm and even, with no central object.
```

### `06-dag-orta.png`

```text
Layer: the middle-distance mountain range with the glowing winding river and valley, spanning the full width and reaching both side edges and the bottom edge. No central peak, no figure. Everything above the mountain ridgeline must be a perfectly flat, solid pure green (#00FF00) background, with no sky, no glow, no haze and no gradient on the green. Crisp edges, no green colors inside the mountains.
```

## Sonra kalanlar

### `02-nebula-sol.png`

```text
Layer: only the large glowing blue and violet nebula arm on the LEFT side of the eye, with its filaments and sparks, in the same position and shape as in the reference. Pure black (#000000) background everywhere else. No eye, no symbols, no mountains.
```

### `03-nebula-sag.png`

```text
Layer: only the large glowing blue and violet nebula arm on the RIGHT side of the eye, with its filaments and sparks, in the same position and shape as in the reference. Pure black (#000000) background everywhere else. No eye, no symbols, no mountains.
```

### `04-goz.png`

```text
Layer: only the giant cosmic eye together with the lace-like web of light that surrounds it, centered, large, front view, same shape and colors as in the reference. Perfectly round iris and pupil. Pure black (#000000) background everywhere else.
```

### `04-goz-kapali.png` (isteğe bağlı, göz kırpma için)

`04-goz.png` ürettikten sonra aynı sohbette, o görseli referans vererek:

```text
The same eye in exactly the same position, size and framing, with the eyelids fully closed. The surrounding web of light stays unchanged. Pure black (#000000) background.
```

### `05-dag-uzak.png`

```text
Layer: only the farthest, hazy blue mountain range near the horizon, spanning the full width and reaching both side edges and the bottom edge. Everything above the ridgeline must be a perfectly flat, solid pure green (#00FF00) background with no glow or gradient. No green colors inside the mountains.
```

### `07-bulutlar.png`

```text
Layer: only a long horizontal band of soft night clouds, as seen above the mountains in the reference, spanning the full width. Pure black (#000000) background everywhere else.
```

### `08-tepe.png`

```text
Layer: only the central dark rocky peak that the shaman stands on, without the shaman, with a flat spot on the summit, reaching the bottom edge. Perfectly flat, solid pure green (#00FF00) background everywhere else. No green colors inside the rock.
```

### `09-saman.png`

```text
Layer: only the shaman, large and centered, full body from head to feet, seen from behind exactly as in the reference: antler headdress, long layered cloak with loose hanging fringes, tall staff with a glowing tip. Perfectly flat, solid pure green (#00FF00) background everywhere else. No rock, no ground. No green colors on the figure.
```

### `10-dag-on.png`

```text
Layer: only the dark foreground rocky slopes in the lower left and lower right corners, with the middle of the image left empty. Perfectly flat, solid pure green (#00FF00) background everywhere else. No green colors inside the rocks.
```

### `11-kartal.png`

```text
Layer: a sprite sheet of one majestic dark eagle with faint blue-violet rim light, in side view flying to the right, shown 4 times in a single horizontal row with equal spacing and identical size: wings fully up, wings half up, wings level, wings fully down. Perfectly flat, solid pure green (#00FF00) background. No green colors on the bird.
```

Semboller, yazılar ve alt süs için görsel üretme; onları mevcut kapaktan ben sökeceğim.

## Gönderirken kontrol et

- Zemin gerçekten düz yeşil ya da düz siyah mı (desen, gölge, geçiş yok)?
- İstenmeyen bir öğe ya da yazı kalmış mı?
- Tarz ve renkler kapakla uyuşuyor mu?

Biri tutmazsa aynı sohbette neyin yanlış olduğunu yazıp yeniden üret; olmuyorsa bana göster, talimatı değiştireyim.
