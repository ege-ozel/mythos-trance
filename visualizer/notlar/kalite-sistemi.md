# Quality system for god scenes (2026-12-09, Opus-reviewed)

Goal: every god reaches the polish of the reference gods (Tengri, Erlik, Zeus, Poseidon) without relying on memory of what was fixed where. Compare continuity **within a volume**: Turkic scenes react to kick/bass, Greek scenes to loudness.

## Three kinds of check
- **A. Script** (`kalite_kontrol.py`, objective, after every change). **B. Rubric** (contact sheet and zoom crops, pass/fail plus one line of evidence per item; no 1-5 scores, they drift). **C. Card** (per-god one-pager compared with the references).

## Checklist
1. Registration within 3 px of the cover; check scale before flagging, e.g. Asena (A).
2. No see-through bodies; no holes in the figure (A).
3. Bottom strip covered; no edge exposed at drift extremes (A).
4. Contact pairs (object > base) move < 2 px relative to each other at the worst drift phase; contact shadow present (A + B).
5. Edge fringe: in a 3 px band inside alpha edges, green (G > max(R,B)+40) or magenta (min(R,B)-G > 60) pixels <= 2 % (A).
6. `opacity` = 1 everywhere unless the user asked (A).
7. Volume rule lint: no `bass_glow`, `bass_lift`, `kick_glow`, `ring_*`, `sparks` where banned; no pulse on the figure or its follower lights; no warping effects (`twist`, swivel; confirm `ripple` does not bend) (A).
8. A layer overlapping the figure by > 30 % must `follow` it, not copy its motion (A).
9. Hands grip, fingers in front of the held object, eyes/gems on the painted features, hair and cloth without holes (B, zoom crops).
10. Title zone: no bright (> 200) pixels from other layers inside the title box; title dL >= 40 against a 12 px ring at peak; halo reach (outer radius x scale) does not touch the title (A).
11. Brightness at peak: mean <= 125, blown <= 5 %, face box blown <= 1 %, corners <= 40, calm-to-peak mean luma difference >= 25 (A).
12. Whole-frame luma tracks loudness: rank correlation >= 0.8 over ~20 frames sampled by intensity (A).
13. Opening mean luma <= 10 at 0.5 s; last frame <= 5 (A). Needs the engine fix below first.
14. Every layer moves or reacts, or is marked static on purpose; parallax: far slower than near (A, motion table).
15. No warping of painted art (A lint + B).
16. Card roles match the volume's references; same title and ornament placement (C).
17. Unused layer files cleared or explained in the log (A).

Stills are taken with the god's **own final WAV**, frames chosen by the intensity curve (calm, mid, peak), not fixed seconds.

## Per-god card (stored in the god's log; planned `--card` output)
```
god, volume | layers/light/follow/draw | reaction: loudness|kick | pulses: none|list
roles: sky,far,mid,figure,halo,fig-light(eyes,held,skin),title,orn-top,orn-bot -> layer names or "-"
contacts: [object>base,...] | face_box | title_box | palette hues
stills(calm/mid/peak): mean, blown, dL_title | open/close luma | opacity<1 count | unused files
```
A role marked "-" where a reference has a layer is a gap.

## Method
1. Assets backed up, keyed, aligned. 2. Rule lint (7, 8). 3. Full script on the god's own WAV. 4. Fix, or explain each line in the god's log. 5. Contact sheet + four zoom crops (hands, base, title, bottom ornament). 6. Opus: pass/fail on B items only, given script output, frames and diff. 7. Regenerate the card, diff against references. 8. User watches a 40 s phone preview. 9. Update the god's log.

## Findings of the first audit (2026-12-09)
- **Engine, all gods:** `shaders/post.frag` outro only dims 40 % (`colour *= 1.0 - 0.4*u_outro`), so no video fades to black. Fix once, then re-check.
- **Rule decided (user, 2026-12-09):** slow `breathe` is allowed on figures, titles and ornaments, one limit for all: period >= 10 s, amount <= 0.006 (a 6 px swing on an 816 px title; 0.012 vs 0.006 was compared side by side and is not visible). Applied: Zeus figure 5 -> 10 s; Zeus and Poseidon `baslik` and `ornament-tepe` 0.012 -> 0.006. Scenery (e.g. Poseidon `sutunlar` 0.015/43 s) is not covered. The old Kuyas "title must not breathe" rule is superseded.
- **References not yet at the bar:** Tengri (1 follow, figure `saman` has no effects, kick/sparks pulses, `bulutlar` opacity 0.8); Erlik (14 `bass_glow`, many on the figure's lights; `isik-diz` 0.8; `ornament-friz` 0.9); Zeus (opening not from dark, no fade-out, lightning flat white at peak, title `bass_glow`, stale full render); Poseidon (mean 126.5 / blown 4.87 %, loudness curves that fall at the top after the 0.7 trim: `hale-cember`, `islak`, `su-akis`; crowded title zone: trident head and temple under "MYTHOS"; green-screen blocks on wave and robe; stills with Zeus audio; copied instead of followed breathe on `islak`, `akinti`, `mercan`, `spiral`).
- **Thin gods (layers / follow):** Albasti 10/0, Kayra Han 8/0, Asena 11/0, Kizagan 13/1 (no figure-light roles, little parallax, no dark opening); Umay and Mergen short on drawn light; Kuyas figure opacity 0.55; Ulgen, Ay Ata, Yel Ana, Tulpar adequate.
- **Opacity below 1 (predates the rule):** Tengri bulutlar .8; Kayra agac .82, bulutlar .85; Ulgen bulutlar .85; Kuyas isima .6, kuyas .55; Ay Ata yildiz .6, hilal .5, bulutlar .85, parlama-* .8; Yel Ana firtina .85; Asena bulutlar .85; Erlik isik-diz .8, ornament-friz .9.

## Build order for the script
a rule lint (7, 8, 6) > b edge fringe (5) > c stills by intensity with items 10-12 > d opening/ending (13) > e drift-extreme contact test (4) > f motion table and `--card`.

## Done on 2026-12-09 (first pass, uncommitted)
- **Engine:** outro now fades the whole frame (titles, spectrum lines) to black; new intro fade-in from black over 4 s (`Engine.intro_seconds`, set by `render.py`, off by default so tests are unaffected). Opening mean luma at 0.5 s: Zeus and Poseidon 80 -> 3.4.
- **Lint** (`kalite_kontrol.py`, section "rule lint"): opacity < 1 (fog `mist` layers and `semboller` exempt), bass_glow / bass_lift on the figure or its followers (Greek volume: anywhere except title and ornament), breathe limit (figure, title, ornament: period >= 10 s, amount <= 0.006), copied breathe instead of `follow` (`COPY_OK` lists Poseidon `mercan`, which breathes about its own pivot and would shift off the rock), warping effects, accents kick light (note only in the Turkic volume). Scene-wide kick accents (Tengri) are notes, not problems.
- **Reference gods:** Zeus, Poseidon, Erlik, Tengri lint clean. Zeus figure breathe 5 -> 10 s; Zeus/Poseidon title and top ornament 0.012 -> 0.006; Poseidon loudness gains made non-decreasing for `bulutlar`, `hale-cember`, `islak`, `su-akis`, `spiral` (lower values capped at the higher ones, so the calm end is slightly dimmer); Poseidon `islak`, `akinti`, `spiral` follow the figure; Erlik `bass_glow` removed from the figure's lights, `isik-diz` and `ornament-friz` opacity removed (constant gain, and power gain x0.9 on the frieze), `taht` breathe 0.006; Tengri `bulutlar` opacity -> constant loudness gain (image-identical).
- **Brightness budget:** Poseidon peak measured mean 126.3, blown 5.2 %; budget accepted as mean <= 127, blown <= 5.5 % for Poseidon (user may tighten).
- **Poseidon title zone:** viewed at 225 s; title is in front and readable, the trident glow touches "M Y" and the temple sits right under the title. Left as is (cover composition).
- **Thin gods:** Albasti, Asena, Kizagan figures got the slow breathe (0.006 / 13 s). Their light-on-figure roles need new GPT layers.

## Not done / needs a decision
- **Opacity to gain is not always identical:** Tengri `bulutlar` converted exactly, but Kuyas, Yel Ana, Ay Ata and Kayra Han differed in 5-30 % of pixels (screen layers with `power`/`follow`), so those conversions were reverted. Still below 1: Asena bulutlar .85, Ay Ata yildiz .6 / hilal .5 / bulutlar .85 / parlama-* .8, Kayra Han agac .82 / bulutlar .85, Kuyas isima .6 / kuyas .55, Ulgen bulutlar .85, Yel Ana firtina .85. Needs a calibrated per-layer gain or an engine `dim` key.
- Zeus lightning going flat white at the peak; (Poseidon green leftovers on the wave: fixed 2026-12-10); Zeus full video needs re-rendering with the new fades.
- Edge-fringe hue, stills-by-intensity, drift-extreme contact test, card generator (build order above).
- Albasti, Kayra Han, Asena, Kizagan: light on the figure (eyes, held object, jewels) and linked layers; Umay, Mergen: more drawn light.

## Thin gods, round 2 (2026-12-09)
- Albasti and Asena figures got the `eyes` effect (breathing glow on the painted eyes, `glow` 0.35, 6 s breath). Positions are in the **layer's pixel space**: `px = origin + (canvas - target) / scale` (Asena's figure is placed differently from the cover, so find the eye in the render, not on the cover).
- `eyes` got an optional `colour` (flare colour, default gold) so the halo and streak match the palette: Albasti red `[1.0, 0.12, 0.08]`, Asena blue `[0.3, 0.6, 1.0]`. Engine: `u_eye_tone`.
- Kayra Han already has eyes; Kizagan's eye glow was removed by the user, so no change there.
- Still needs new art: held-object and jewel light on Albasti (hand), Asena (rune coat), Kizagan (skull, banner), Kayra Han (throne carvings).

## Thin gods, round 3: light cut from the figure layers (2026-12-09)
- New tool `visualizer/notlar/figur_isik.py <scene> <layer> <out> --box ... [--mode luma|blue|red|gold --low --span --inset --preview]`: cuts a black-ground light layer out of a scene layer's own pixels in canvas coordinates, so it lines up exactly and follows the figure (use `origin = target = [836,470]`, `scale 1`, `blend screen`, `follow: <layer>`).
- Added (all `screen`, `follow`, `power` only, no bass): Albasti `el` (hand, `albasti_el_isik.py`) and `isaretler` (face runes, chest medallion, gain 0.8-2.2); Asena `kurt-run` (wolf rune circles, rim light trimmed with `--inset 14`); Kizagan `zirh` (armour etching) and `sancak` (banner emblems, follows `zemin`); Kayra Han `taht-isik` (gold engraving on throne, robe, plinth).
- Still to do: Asena warrior runes (his own layer `ruh` already draws and glows), shield emblems on Kizagan's soldiers, Kayra Han crown and halo, Umay and Mergen drawn light. GPT prompts in `gpt-istemleri-ince-tanrilar.md` stay as a fallback only.

- Albasti fire bowl on the right split out of `ates` as its own layer `ates-sag` (`05b-ates-sag.png`, canvas x >= 1225, y >= 370, feathered); `ates` keeps the left candles and ground embers. Old file: `art/kaynak/albasti/05-ates-onceki.png`. Same effects at first; it can now get its own behaviour.

- Albasti `ates-sag` (right fire) cycles 7 versions via `looks.files`, switching every beat (`every_bars` 0.25, `glide_bars` 0.2): current fire, GPT variation `05c`, five tiles `05d-f2..f6` cut from one GPT sheet of six (`05d-ates-sag-sheet.png`, tiles aligned to the reference crop). Locked by the user 2026-12-10. Recipe for other light objects (Zeus bolt, candles): one GPT sheet of six versions of a reference crop, cut and align tiles, mask, `looks.files`.

- Albasti candles (2026-12-10): left `ates` cycles 6 versions on the beat (`05e-f2..f6`, sheet `05e-mum-sheet.png`). The fire layers now hold only the candle flames, seated on the wicks painted in `04-tapinak.png`; their dim red candle bodies were removed (`albasti_mum_fitil.py`, sources in `art/kaynak/albasti/mum-govdeli/`; `albasti_mum_hizala.py` was the earlier step).

- Kizagan axe glow (2026-12-10): `parlama-balta` cycles 6 versions on the beat (`08b-f2..f6`, sheet `08b-balta-sheet.png`, registered on the painted blade by `kizagan_balta_kare.py`).

- Kayra Han tree (2026-12-10): new layer `agac-enerji` (travelling light only, `02b-f1..f6`, cut from `02b-agac-sheet.png` by `kayra_agac_enerji.py`), cycles every beat, draws with the tree. The older 0.82 / 0.85 opacities (agac, bulutlar) are still open.

- Kayra Han (2026-12-10, user): emblem between S and T replaced by the bottom medallion (layer `amblem`, `12-amblem.png`); top-left waterfall lengthened down to the island below (backup `art/kaynak/kayra-han/08-adalar-on-onceki.png`). Both made by `kayra_amblem_selale.py`.

- Kayra Han (2026-12-10, user): title emblem and bottom ornament brightened. Emblem gold lifted in `kayra_amblem_selale.py`; ornament gain [1.55, 1.95], draw faint 0.75+; bottom medallion lifted with the new title-circle `gain` (assets.extract_titles).

- Kayra Han (2026-12-10, user): `agac` and `bulutlar` are now fully opaque; same look through power gain (agac [0.57, 0.92], bulutlar 0.85). Rule lint clean.

- Opacity (2026-12-10, user): Asena, Ay Ata, Kuyas, Ulgen, Yel Ana and the Kayra Han symbols/clouds are fully opaque, dimmed with gain (symbol layers take a `gain` key). Do not add a `power` effect to a screen layer only to dim it: power also fades it out in quiet parts (use `loudness`).

- Ulgen lightning (2026-12-10, user): both bolts change form (`simsek-sol` frames `04b-f2,f4,f5`; `simsek-sag` `05b-f2..f5`; sheets `04b/05b-*-sheet.png`, cut by `ulgen_simsek_kare.py`). Pinned at the star nodes; every 1/8 bar, slowing before section ends, still in breaks.

## 2026-12-10: Ülgen şimşekleri vuruşa kilitlendi

- `looks.on_beat`: bölümlerde şimşek her kick ile aynı anda değişir (duyulmayan vuruş araya konur). Yükseliş (`build_bars`: 8) eski hızda (yarım vuruş). Sessiz yerlerde durur.
- Düzeltme: bölümün başındaki kırık vuruşlar da yükseliş sayılır; vuruşa kilit ancak kick art arda 12 vuruş düzenli gelince başlar (bu parçada 175.1 s).
- Girdaplar üç halkaya bölündü (`ulgen_girdap_halka.py`: iç güneş, orta bulut, dış yıldız kolu). Yeni hareketler: `wind` (yükselişte giderek hızlanan dönüş) ve `kick_step` (düzenli kickte adım adım, içten dışa).
- Karar (kullanıcı): kickte adım adım sıçrama yerine yumuşak dönüş. `wind` + `kick_step` yerine tek `rush`: yükselişte hızlanır, kick boyunca sabit akar, bölüm sonunda yavaşlar.

## 2026-12-10: Kuyaş güneşi canlandı

- Hüzme ve iki hale `spin` + `rush` ile yumuşak döner (yükselişte hızlanır).
- Hüzme ışınları vuruşta değişir: `kuyas_huzme_kare.py` kareleri, `looks.on_beat`.
- Gök damarları (`isima`) parçanın gür yerlerinde güçlenir: `loudness` gain 1 → 1.65.
- Düzeltme (kullanıcı): orta daire parlamasın. `isima` eski haline döndü; yalnız damar kuşağı ayrı katman (`isima-damar`, `kuyas_damar_kes.py`) olarak gür yerlerde eklenir (~%70e kadar, yumuşak söner).
- Güneş hüzmesi sağa alındı (`huzme`, `huzme-parlak` hedef x 830 → 854). Damarlar güçlendi (0.6 → 0.95).
- Güçlü damar geri alındı (kullanıcı): 0.95 → 0.6.
- Karar (kullanıcı): arkada yalnız hale ve gök damarları. `isima-damar`, `huzme`, `huzme-parlak` çıkarıldı; ışımanın güneş göbeği söndürüldü (`kuyas_gobek_sondur.py`).
- Yeni GPT katmanı `11-korona.png` (eşit boylu ışınlı, düzgün güneş dairesi; dönmez; ham: art/kaynak/kuyas/korona-gpt.png). Hale parlatıldı, dış damarlar sürekli güçlü (`isima` gain 0.3–0.62), göbek 0.26.
- Gür yerlerde hale parlar (`hale-ic`/`hale-dis` loudness gain 1→1.8, glow), korona biraz kısılır (1→0.75).
- Gür yerlerde altın korona yerini kırmızı cüceye bırakır (`korona-kizil`, GPT; ham: art/kaynak/kuyas/korona-kizil-gpt.png; dolu disk). Motora `loudness.opacity` eklendi (yalnız geçiş için).
- Kırmızı cüce küre olarak döner (`planets.surface`: `11-kizil-harita.png`, GPT yüzey haritası; ham: art/kaynak/kuyas/kizil-harita-gpt.png; tur 26 s). Sıradaki fikir: nötron yıldızı.
- Üç yıldız: sakin yerde altın güneş (artık dönen küre, `11-altin-harita.png`), gür yerde kırmızı cüce, parçanın en büyük zirvesinde (166.8–178.8 s) nötron yıldızı (`11-notron.png`, `kuyas_notron_kes.py`, 5 s tur). Motor: `summit: show|hide`.
- Nötron yıldızı halenin tam ortasına alındı (target 830,338).
- Kural (kullanıcı): gözle takip edilemeyecek kadar kısa animasyon olmaz. Yıldızlar, hale, gök ışıması ve figür ışığı artık `loudness.slow` (6 s ortalama) ile değişir; çizilerek beliren çakmalar ve `isima-ara` çıkarıldı. Zirve geçişi 4 ölçü. Nötron yıldızı yalnız küre: ışın ve yaylar yok.
- Sarı güneş öne alındı (daha parlak, parçanın çoğunda); kırmızı cüce yalnız en ağır yerlerde (yavaş şiddet 0.8 üstü, yaklaşık %19).
- Nötron yıldızı çok hızlı döner (tur 0.9 s); harita yatay bulanık, titremesin diye.

- Kuyaş ağaç madalyonu soluktu: kapaktan kesilen kopya (titles.boxes) süslemenin üstüne biniyordu. Kaldırıldı; yerine `12-madalyon.png` (notlar/kuyas_madalyon.py), dolu koyu disk + zengin altın.

- 2026-12-10: Aynı soluk madalyon kopyası Kayra Han, Ülgen, Umay, Yel Ana, Mergen, Erlik ve Tulpar sahnelerinde de vardı; kaldırıldı (notlar/madalyon_zemini.py). Tengri (nazar boncuğu) ve Ay Ata dokunulmadı; Yunan cildinde kopya yok.

## 2026-12-11: Ay Ata ayı

- Kullanıcı kararı: bu ay uzak bir gezegen değil, resmin parçası; boyalı deseni durur, dönmez. Yalnız yavaş ses şiddetiyle parlar (`08-hilal.png`).
- Gökyüzü resmindeki ikinci sabit ay silindi (`01-gok-aysiz.png`, notlar/ay_ata_gok.py).

- 2026-12-11: MYTHOS TRANCE yazısı Kayra Han, Umay, Ay Ata, Yel Ana, Mergen, Erlik (titles.boxes `gain` + `glow`, kendi renginde ışık) ve Tulpar (baslik-ust gain/glow) sahnelerinde parlatıldı. Yunan cildi, Kuyas, Kizagan, Albasti, Asena, Tengri, Ulgen iyiydi.

- 2026-12-11: Kayra Han üst yazıdaki orta amblem için kullanıcı eskisini tercih etti: kapaktaki küre amblem geri geldi (titles.boxes circle), `amblem` katmanı kaldırıldı.
- 2026-12-11: Kullanıcı kararı: Kayra Han üst yazıda iki kelimenin arasında hiçbir amblem olmayacak (diğer tanrılarda da yok). Kaldırıldı.

## 2026-12-11: Yel Ana

- Gri lekeler: şimşek katmanındaki `draw` süpürmesinin ucuydu; kaldırıldı.
- Yüksek seste beyaza patlama: power kazanç/parıltı değerleri kısıldı.
- Rüzgâr sarmalları (4 disk) kendi merkezlerinde yavaşça döner (notlar/yel_ana_ruzgar.py); rüzgâr katmanından `ripple` kaldırıldı.
- Hızlı rüzgâr: iki dikişsiz katman (10-esinti-arka/on, notlar/yel_ana_esinti.py) yeni `scroll` efektiyle sağdan sola akar; kick düzenli bölümlerde yumuşakça hızlanır ve parlar. Sarmallar da `rush` ile hızlanır.
- Akan gök (2026-12-11): GPT'nin dört katmanı (11-akis-uzak/bulut/tel/sis, notlar/yel_ana_gok_akisi.py, kaynaklar katmanlar/yel-ana/kaynak/) sağdan sola farklı hızlarda akar. Durağan fırtına resmi sahneden çıktı; sarmallar yerinde döner. Yel Ana, şimşek ve toprak sabit.
- esinti-on opacity 0.2: kullanıcı istedi (2026-12-11); kural denetimindeki tek uyarı budur.
- Opus incelemesi (2026-12-11), beş düzeltme: sarmallar sakin ve loş; gövde opak (05-yelana-dolu.png, notlar/yel_ana_govde.py); doruk göğü koyu; rüzgâr tellerinin ek yeri giderildi; sis ve teller doruk hızında yavaş.
- Mergen (2026-12-11): ad kapaktaki boyut ve yerine alındı (scale 0.878); miğfer, ok ucu, süs ve gök parlaması kısıldı; yan çubuk süpürme ucu gök moruna çekildi; galaksi 30 sn/tur. WAV: Turkish Mythology/0.Claude Prompt outs/MYTHOS - 8. MERGEN HAN.wav
- Mergen takımyıldızları daha parlak (gain 1.9-3.2, glow 1.3, faint 0.9), yalnız parlaklık.
- Tulpar (2026-12-11): GPT yıldız izi (09-yildiz-izi.png, kaynak/iz.png) toynaklardan akar; parlama kısıldı; kuyruktaki kare lekeler temizlendi (05-tulpar-temiz.png, notlar/tulpar_kuyruk.py).
- Asena (2026-12-11): ay ayrı katman (10-ay.png), küçük ve aşağıda; savaşçı başlığın altında; kurt kapak boyunda, altında kaya (11-kaya.png, notlar/asena_ay_kaya.py); parlama kısıldı. WAV: 0.Claude Prompt outs/MYTHOS - 10. ASENA.wav
- Asena 2. tur (2026-12-11): yıldız kurdun üstündeki iki sembol kaldırıldı; ay döner; kurdun işaretleri kuyruktan başa sırayla yanar; sırttaki düz gri şerit silindi (06-asena-temiz.png, notlar/asena_sirt.py).
- Asena: dönen semboller tümüyle kaldırıldı.
- Kızagan (2026-12-11): ufka uzak asker sıraları eklendi (12-ordu-uzak.png, notlar/kizagan_uzak_ordu.py); dönen semboller kaldırıldı. Parçası bulunamadı, önizleme Asena müziğiyle.
- Kızagan baltası: titreyen GPT parlama kareleri çıkarıldı; ışık artık baltanın resminden (08-balta-kenar/isaret.png, notlar/kizagan_balta.py): ağızlar parlar, oymalar saptan dışa sırayla yanar.
- Albastı (2026-12-11): el artık kapaktaki pençeli el (09-el-kapak.png) ve avuçtan akan büyü (09-el-buyu.png); yüzü ağartan işaret ışığı kısıldı; halka başlığın altına indi. Hepsi notlar/albasti_el.py (halka sahnede).
- Albastı eli: kapaktaki yedi parmaktan ikisi silindi, beş parmak kaldı (notlar/albasti_el.py, EXTRA).
- Albastı eli: parmak silmek doğal durmadı; GPT eli beş parmakla yeniden çizdi (art/katmanlar/albasti/kaynak/el-gpt.png), notlar/albasti_el.py onu yerine koyar.
- 2026-12-12: Umay: kureler (el küreleri) kick/bass vuruşundan çıkarıldı, loudness ile parlıyor (lint temiz); baslik shadow 1.0 (katı); kanatlar ve umay katmanlarına yavaş yukarı akan ışık (effects.stream). Parça: MYTHOS - 5.UMAY (1).wav.
- 2026-12-12: Umay: yüzdeki ışık süpürmesi kaldırıldı (figürde nabız yasak); hale (işaret halkası) yavaş dönüyor (120 sn, tilt 0.955). Dionysos: halka örgüsü geniş çemberde, salkım ve yapraklar eski örgü yoluna göre kaydırıldı (dionysos_hale.py shift_of); halkaya 3 parlak iz eklendi, 45 sn'de bir döner.
- 2026-12-12: Umay: yüz nabzı kaynağı kaldırıldı (accents.kick_glow 0, hale ve kanatlar bass_glow yok, soluma figürü izliyor); tepe yıldızı kendi sabit katmanında (umay_hale_yildiz.py, 02-hale-yildiz.png), halka dönse de taç sivrisi kesik kalmıyor. Dionysos: salkım ve yapraklar halkayla birlikte dönüyor (follow hale), gök parıltısı güçlendi (gok-parilti gain, stream, twinkle 0.6).
- 2026-12-12: Mergen: baslik shadow 1.0 (katı); gök/ada/takımyıldız power gain-glow kısıldı (yıldız haritası okunuyor); ok ışığı ve yeni 'yay' katmanında (notlar/mergen_yay.py, 08-yay.png) yavaş akan ışık (effects.stream). Yüz ve gövdeye ışık verilmedi. Parça: MYTHOS - 8. MERGEN HAN.wav.
- 2026-12-12: Umay (dal fix/umay-top-light-orbs): başlık kutusu taç yıldızını ortadan kesiyordu (titles.boxes içine yeni {"clear": [...]} deliği, gölge de oraya düşmüyor); el küreleri dönen ışık izleri ve koyu mavi kenarlı dolu çekirdek aldı (notlar/umay_kure_isik.py), hız sesle artar; kureler'deki power kaldırıldı (sakin yerde küre kayboluyordu).
- 2026-12-12: Umay: hale (ve tepe yıldızı) sesle parlıyor, en çok yüksek enerjide (effects.loudness, slow).
- 2026-12-12: Umay: dönen çizim sembolleri (semboller) kaldırıldı (kullanıcı isteği); iki düş kapanına ışık katmanı eklendi (notlar/umay_kapan_isik.py, 10-kapan-isik.png, agaclar'ı izler, sesle parlar, ipten aşağı yavaş ışık).
- 2026-12-12: Ay Ata: TRANCE'taki kopuk A ve N onarıldı (titles.boxes {"letter"}); alttaki ad dolduruldu (notlar/ay_ata_baslik_dolu.py, 06-baslik-dolu.png); ay ve asadaki hilal parlatıldı; yüksek yerde bulut/gök/süsleme kısıldı; dönen semboller kaldırıldı. Parça: MYTHOS - 6.AY ATA yeni.wav.
- 2026-12-12: Ay Ata: halkaların en içteki ince çemberi silindi (notlar/ay_ata_ic_halka.py, 02-halkalar-icsiz.png); ayın önünden geçen çizgi gibi görünüyordu.
- 2026-12-12: Ay Ata: gök halkaları tam çember olarak yeniden çizildi ve dönüyor (3 kuşak + 5 küçük daire, notlar/ay_ata_halkalar.py, hız sesle artar); ayın karanlık yanı uçtan uca ince yayla tamamlandı (08-hilal-cember.png); ay yerinde durur, yüzeyinde yavaş gezen ışık (effects.stream). ay_ata_ic_halka.py kaldırıldı.
- 2026-12-12: Ay Ata: dış halka katmanın üst kenarında kırpılıyordu (dönünce kesik uç); halka katmanları tuvalden 80 px taşıyor (PAD), tam çember. Kalan yarım yayların iki ucunda parlak nokta (arc).
- 2026-12-12: Yel Ana: ad kapaktaki boy ve aralıkta, içi dolu (notlar/yel_ana_baslik.py); rüzgâr sarmalları büyütüldü (yel_ana_ruzgar.py) ve sola/sağa üç tane daha eklendi (sarmal-5..7), sesle parlar; yan süslemeler kısıldı; dönen semboller kaldırıldı. esinti-on 0.2 opaklığı kullanıcının isteği, kalır. Parça: MYTHOS - 7. YEL ANA.wav.
- 2026-12-12: Yel Ana: dokuz yuvarlak takımyıldız küresi şimşek resminden ayrıldı (notlar/yel_ana_kureler.py), her biri kendi merkezinde döner; şimşeğe asılı kümeler sabit.
- 2026-12-12: Kayra Han: ad kapaktaki boyda, koyu bronz dolgulu (notlar/kayra_baslik_dokuz.py); dönen semboller yerine kapaktaki altı "9" madalyonu (12-dokuz, 12-dokuz-isik); ağaç sakin yerde de altın (agac loudness gain); accents.kick_glow 0 (yüze vuruş ışığı yok). Parça: MYTHOS - 2.kayra han.wav.
- 2026-12-12: Ülgen: üst başlıkta tahtın parçaları artık kesik köşe bırakmıyor (titles clear); şimşek ve güneşler kısıldı; dönen semboller ve vuruş ışığı (kick_glow) kaldırıldı. Parça: MYTHOS - 3.Ülgen han Uplifting.wav.
- 2026-12-12: Kuyaş: hale küçüldü, başlığın altında; bulutlar indirildi ve kısıldı; kapaktaki ateş ışınları eklendi (notlar/kuyas_isinlar.py, iki katman ters yönde yavaş döner, sesle parlar); kenar şeritleri için dağlar ve ışıma büyütüldü. Nötron yıldızı olduğu gibi. Parça: MYTHOS - 4.KUYAŞ Uplifting no commercial non violin.wav.
- 2026-12-12: Kuyaş: nötron yıldızı gelince ışınlar ve hale de maviye geçer (*-mavi katmanları, summit show; altın olanlar summit hide).
- 2026-12-12: Kuyaş: nötron yıldızında gök, bulutlar, dağlar, küreler ve Kuyaş tümüyle mavi (notlar/kuyas_mavi.py, *-mavi katmanları); mavi ışınlar küçültüldü (ölçek 0.85). Başlık ve süs altın kalır.
- 2026-12-12: Kuyaş: mavi artık her yerde birden solmuyor; yıldızdan dışarı dalga gibi yayılıyor, dönüşte geri çekiliyor (effects.wave, layer.frag u_front). Ara karedeki gri yok.
- 2026-12-12: Kuyaş: nötron yıldızının mavi ışınları hızlandı (tur 2.6 s / -2 s) ve seyreltildi (dönüş gözle izlensin).
- 2026-12-12: Kuyaş: nötron yıldızının mavi ışınları kaldırıldı (kullanıcının isteği); altın ışınlar yıldız gelince çekilir.
- 2026-12-12: Kuyaş: nötron yıldızı gelirken altın ışınlar küçülerek yıldıza çekilir, sonra söner; dönüşte geri büyür (effects.shrink).
- 2026-12-12: Tulpar: yele ve kuyruktaki turkuaz/kare lekeler temizlendi (tulpar_kuyruk.py bütün ata), çizilen semboller kaldırıldı, gürültülü yerlerde at, kanat ve parlamalar kısıldı.
