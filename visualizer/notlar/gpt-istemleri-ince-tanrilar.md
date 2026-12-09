# GPT prompts: light-on-figure layers for the thin Turkic gods (2026-12-09)

For Albasti, Asena, Kizagan and Kayra Han: the missing "figure-light" roles from the quality audit (`kalite-sistemi.md`). Each item is one extra **light layer** (screen blend, black background) that glows with the music, like Erlik's `isik-*` and Dionysos' / Athena's `parilti` layers.

## How to run each prompt

1. Use the layer chat ("Katman Görseli Oluşturma", see `yunan-cildi.md`) or the god's own chat. Attach **two** images: the god's cover (`art/kapaklar/<cover>.png`) and, when asked, the god's figure layer (`art/katmanlar/<god>/0x-<god>.png`).
2. Paste the **common text**, then the item's text. English is fine.
3. Ask for 16:9 (1672x941 or larger), pure black (#000000) background. One item per image. Do not ask for "light, purple/blue" wording alone: that once made GPT draw lightning. Say "the existing engraved lines of X, made to glow".
4. Download into `art/kaynak/<god>/gpt-ham/`. Then align to the cover:
   `python visualizer/notlar/katman_hizala.py "<cover>" <raw.png> art/katmanlar/<god>/<name>.png black`
   (drops anything below ECC 0.5; check the result against the cover).
5. Scene wiring (I do this): `blend screen`, `follow: <figure layer>`, `effects.power` (gain + glow, `appear`/`draw` for the opening), **no** `bass_glow` (rule lint), start from dark. Lint and a before/after crop follow.

**Common text**

```text
Use the attached cover as the exact reference for position, size, art style, colours and level of detail. Create ONE separate animation light layer from this artwork. Show ONLY what is described below, in exactly the same position, size, rotation and shape as in the cover (the layer will be laid over the cover pixel for pixel). Everything else must be pure black #000000. No text, no letters, no logo, no frame, no new elements, no new shapes, no lightning, no sparks, no smoke. Keep the cover's colour palette.
```

## Albasti (cover `12.Albastı.png`, red)

### `A1-el` (the outstretched hand)

```text
Layer: only the outstretched hand on the LEFT side of the image, with its long nails and the red energy glowing on the palm and between the fingers, exactly as in the cover. The sleeve ends where it ends in the cover. Pure black everywhere else (no face, no hair, no robe, no background).
```

### `A2-gogus` (chest jewellery)

```text
Layer: only the pendant medallion and the beaded chains on her chest, and the ornamental brooch at the collar, exactly as in the cover, with their metal glinting in red light. Pure black everywhere else.
```

### `A3-alin` (forehead mark and face runes)

```text
Layer: only the engraved rune marks on her forehead and cheeks, exactly as in the cover, glowing deep red. Pure black everywhere else (no eyes, no skin, no hair).
```

## Asena (cover `10.Asena.png`, blue-silver)

### `S1-kurt-runlar` (runes on the wolf)

```text
Layer: only the glowing circular rune sigils and rune lines engraved on the wolf's body (shoulder, flank, front leg, hind leg) exactly as in the cover. The fur itself must be pure black; only the glowing engraved runes remain, with a faint soft glow around each line. No eyes, no constellation, no moon.
```

### `S2-savasci` (ghost warrior)

```text
Layer: only the engraved circular rune medallions and the glowing outline strands on the translucent warrior standing behind the wolf (helmet, armour, flowing hair wisps), exactly as in the cover. Pure black everywhere else (no wolf, no moon, no sky).
```

## Kizagan (cover `11.Kızagan.png`, red)

### `K1-zirh` (armour etching)

```text
Layer: only the fine engraved scale and rune pattern on his armour, shoulder plates, belt and helmet, exactly as in the cover, as thin glowing red lines; the metal itself must be pure black. The axe, the skull, the banners and the soldiers are NOT included.
```

### `K2-sancaklar` (banner emblems)

```text
Layer: only the glowing round emblems on the two big banners (left and right) and the emblems on the two round shields, exactly as in the cover, glowing red. The cloth, poles and soldiers must be pure black.
```

(Eye glow was removed by the user; the axe already has `parlama-balta`, the skull has `kurukafa`.)

## Kayra Han (cover `2.Kayra Han.png`, gold)

### `Y1-sutunlar` (throne pillars and plinth)

```text
Layer: only the glowing "9" numeral marks and rune lines on the two tall throne pillars beside him, and the rune band running along the front of the stone platform under him, exactly as in the cover, as bright gold engraved light. The stone must be pure black.
```

### `Y2-cuppe` (robe embroidery and medallion)

```text
Layer: only the gold embroidery lines on his robe and sleeves and the "9" medallion on his chest, exactly as in the cover, as glowing gold lines. The cloth, beard, hands and face must be pure black.
```

### `Y3-tac` (crown and halo)

```text
Layer: only the antler crown, the thin halo ring and the round mandala disc behind his head, exactly as in the cover, glowing gold. Pure black everywhere else (no face, no beard, no trees).
```

## After the images arrive

- I align them (step 4), wire them in (step 5) and run the lint and a before/after crop per god.
- Suggested order: Albasti (A1, A3), Asena (S1), Kizagan (K1, K2), Kayra Han (Y1, Y2): the first image of each god decides whether the rest are worth asking.

## Result of the first GPT run (2026-12-09)
- **A1-el (Albasti hand)** was generated (`art/kaynak/albasti/gpt-ham/A1-el.png`) but GPT **redrew** the hand about twice as large with another pose and long nails; `katman_hizala.py` scored ECC 0.2 (< 0.5) and dropped it. The scene's figure also has a *corrected* hand (short nails), so even the cover's hand would show as a ghost double.
- **What worked instead:** `visualizer/notlar/albasti_el_isik.py` cuts the light layer from the scene's own figure layer (lit pixels inside a hand box, soft edge), saved as `art/katmanlar/albasti/09-el.png`, wired in as layer `el` (screen, follows the figure, `power` gain 0.4-1.1, glow 0.25).
- **Lesson:** GPT redraws held and body parts (hands, faces); do not ask it for those. Ask GPT only for **separate ornament sets that are reproduced as a pattern** (runes, emblems), and for everything that is on the figure itself cut the light from the figure layer in code, as above. Prompts A2, A3, S1, S2, K1, K2, Y1-Y3 are still unsent; try the code route first where the part is lit in the figure layer.
