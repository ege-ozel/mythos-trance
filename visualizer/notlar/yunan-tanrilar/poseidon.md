# Poseidon log

## Live files
- Scene: visualizer/scenes/poseidon.json · Layers: art/katmanlar/poseidon/ · Sources: art/kaynak/poseidon/ · Cover: art/kapaklar/yunan/2.Poseidon.png (1672x941)
- Audio: `C:\Users\4D\Downloads\Poseidon.wav` (do not search for other files, ask)
- GPT layer chat: https://chatgpt.com/c/6b17ff02-31d8-83ea-9e8d-98cef84fb6c0 ("Katman Görseli Oluşturma"; English prompts fine; the old Greek-volume chat does not open)
- Backups: art/yedek/poseidon-20261209/ (layers + json before the 09 Dec session)
- Generator scripts: notlar/poseidon_katman.py (light layers), poseidon_at.py (foam horses), poseidon_mercan_karisim.py (left seahorse rock)

## Layers added or changed
- kopuk, deniz-catlak(+sutun), mercan-parilti, mercan-islak, gok-parilti(+b), dalga-parilti, bulutlar, trident-simsek(+cakma), trident-el (hand + staff + trident, separate)
- halo: hale-cember + hale-cember-cakma, centre 832,537, pivot 830,426.5; colours in the lightning `looks` cycle
- title: same as Zeus (tint 0, hue 0, gain 0.95)
- 09 Dec: **kopuk-atlar** (19-kopuk-atlar.png): the three foam horses as their own layer, lifts a little on the bass, brightens with loudness
- Island top temple is the GPT Sounion-style Doric temple (03-ada.png only). Cover NOT updated: decided to leave the cover alone (video does not use it except for alignment).
- Corals and seahorses redrawn by GPT (05b-mercan.png). 09 Dec: left seahorse rock and the lower coral base blended into the throne rock; other corals and the right seahorse stay.
- Old figure moved to art/kaynak/poseidon/05-poseidon-eski-figur.png. The laurel ring (poseidon-hale-defne.png) is deliberately unused.
- Light layers near the hand: trident light and spiral fade softly (smoothstep, 55 px) around the hand; the hand cuts.

## Spear light at the hand (09 Dec, user)
Light on the trident staff used to be cut far too early (55 px fade over the whole staff and forearm). Now `notlar/poseidon_el_solma.py` cuts only the fist and forearm skin with an 18 px soft edge and rebuilds 17-trident-simsek.png and 05c-spiral.png from the raw GPT files; mask in art/kaynak/poseidon/el-solma-maske.png (also applied to faz1 in poseidon_trident_faz.py). Re-run poseidon_el_solma.py first, then poseidon_trident_faz.py, if either changes. Backups of the old files in art/yedek/poseidon-20261209/.

## Decisions
- Dim with gain/glow, never opacity. No warping. No pulses on the figure. No new tests.
- 2026-12-09 user: cover stays; left seahorse may blend more (done), the other corals and the right seahorse are fine.
- 2026-12-09 user: left/right is always the viewer's side (see CLAUDE.md).

## Open questions
(none)

## Measurements
- 3:45 still: blown >250 4.87% after items 1–11 and the 0.7 trim (was 9.88%), mean luma 126.5. 320 tests OK. No opacity keys.

## The 9 items (order: 1–4 first)
1. Foam horses as a layer: **done 09 Dec** (not yet seen in motion).
2. Staged trident discharge: **first pass done 09 Dec** (stills only, not seen in motion). Layers trident-faz1 (GPT calm, aligned by ECC), trident-faz2 (mix), trident-simsek (faz3, default), trident-faz4 (code bloom of faz3), trident-simsek-cakma (old peak copy), trident-arka (faz3 larger, behind the figure). Phases follow loudness, not structure (faz1 about 0–0.3, faz2 0.2–0.7, faz3 0.5+, faz4 above 0.85). Script notlar/poseidon_trident_faz.py; GPT calm image art/kaynak/poseidon/poseidon-trident-faz1.png. GPT's blazing request filled the whole frame and lost the trident shape, so it was dropped (poseidon-trident-faz4.png unused). Same teal/blue/purple `looks` as before. Scene backup before this: art/yedek/poseidon-20261209/poseidon-oncesi-faz.json.
3. Water flowing down the figure: **second GPT pass done 09 Dec** (not seen in motion). GPT redrew our exact figure on black, darkened, with bright thick water (poseidon-su-agir.png; ECC 0.93); `su-akis` (05h-su-akis.png) keeps the cyan pixels (script notlar/poseidon_su_akis.py), gold/skin/trident head/eyes excluded. Drawn downward every 4 bars from four tips, loudness gain [[0,0.4],[0.3,0.6],[1,0.85]]. Earlier tries (poseidon-su-akis.png, poseidon-su-islak2.png) unused.
4. Cyan eye glow: **done 09 Dec** (code only): `goz` (05i-goz.png, script notlar/poseidon_goz.py), eye centres (818,314) and (859,316), light layer, loudness gain, no pulse.
5. Second cloud layer on the right: **done 09 Dec** (`bulutlar-sag`, 18b-bulutlar-sag.png, right half of the old clouds at 1.3x, drifts the other way, period 41 s). Script notlar/poseidon_guc.py.
6. Falling spray and mist: **done 09 Dec** (`sis`, 20-sis.png, after `ada`; mist plus fine drop streaks, drifts down/up 38 px, loudness gain). kalite_kontrol "edge exposed" on it is a false alarm (black screen layer).
7. Light beams from the halo: **done 09 Dec** (`isinlar`, 21-isinlar.png, 54 narrow rays, kept within 415 px of the pivot (830,426) so spinning never shows the image edge; spins with the halo's speed idea turn 150 / fast_turn 40). First try had long rays that showed hard edges when rotated.
8. Slow whirlpool: **done 09 Dec** (`girdap`, 22-girdap.png, flat ellipse spiral at (836,862), spin with tilt 0.1, before `sutunlar`, low gold gain).
9. Shockwave ring: **done 09 Dec** with the engine ring (post.frag): anchors.eye moved to the trident head (590,100) (it was a copy of Zeus's 836,188 and wrong), iris_radius 55, ring_speed 900, ring_reach 520, ring_opacity 1.0 (the ring's own intensity, the item itself). Thin and subtle; judge in motion, widen only by editing the shader (shared by all scenes, ring is off elsewhere).
10. Left seahorse sits on the rock: **done 09 Dec** (user): contact shadow under and right of the seahorse in 05b-mercan.png (poseidon_mercan_karisim.py).
11. Brightness: poseidon_kis.py scales the loud end (x>0.4) of every screen layer's loudness gain by up to 0.7 (not title, ornaments, eyes); always starts from art/yedek/poseidon-20261209/poseidon-oncesi-kisma.json. 3:45 blown 9.88% -> 4.87%, mean 126.5.

## Before showing the user
Run `python visualizer/notlar/kalite_kontrol.py visualizer/scenes/poseidon.json --still <frame.png>`, give its output + a few frames + the change summary to an Opus review agent (video editor / compositor persona, read only). Then calm (0–20 s) and loud (215–235 s) previews + phone copy (`scale=1280:720 -b:v 900k`), send with SendUserFile.

## 09 Dec, second round (user: gradual waves, bolder coloured shockwave)
- Trident layers (faz1, faz2, simsek, faz4, simsek-cakma) now repeat the `draw` every 8 bars (draw 2, pale 2 bars, faint 0.25; faz1 draw 3/pale 3, faint 0.1): the light builds up from the tip and dissolves gradually. `spiral` got a draw too (every 8 bars, offset 4, draw 3/pale 3, faint 0.15, opening at 2 s) so quiet places show the spiral appearing slowly. Backup before: art/yedek/poseidon-20261209/poseidon-oncesi-ciz.json.
- Shockwave: engine change (visualizer/engine.py `_set_ring`, shaders/post.frag `u_ring_colour`, `u_ring_width`): a layer with `effects.ring_colour` {width, bright} gives the ring its current look colour. On `trident-simsek` (width 12, bright 0.6). accents ring_speed 850, ring_reach 720, ring_opacity 1.4.
- 09 Dec, ring rhythm (user): ring followed jittery detected kicks (30–120 ms off) and fired in quiet parts. Now `motion.beat_ages` gives a steady beat grid (section beat, phase = locally weighted average of the kicks) passed to the engine as `ring_age`, and `ring_colour.only_above` [0.65, 0.85] on trident-simsek gates the ring by loudness intensity (u_ring_gate), so it only fires in the strongest parts and stays off in quiet parts and bridges. Tests 320 OK.
- 09 Dec, **no pulses, no shockwave** (user): the track is not in steady tempo. Removed the engine ring (accents ring_* = 0, ring_colour effect gone), the beat-grid experiment (code reverted), `bass_lift` on kopuk-atlar (horses) and `bass_glow` on akinti, mercan, baslik, ornament-tepe. Left: spin, drift, slow breathe, loudness-driven brightness (gain/glow/energy_glow). Backup before: art/yedek/poseidon-20261209/poseidon-oncesi-nabiz.json. Engine keeps the inert `ring_colour`/`u_ring_gate` hooks. Zeus still has `bass_glow` 0.25 on two layers (user thinks Zeus has no pulse; not changed).
- 09 Dec (user): Zeus's top ornament brightens/dims with the song's energy (`power` gain [0.75,1.119], glow 0.331). Poseidon's `ornament-tepe` had no `power`, so it was added (same values). Not a pulse: slow, follows power level.
- 09 Dec (user): title (baslik) also got Zeus-style power brightness (gain [0.75,1.119], glow 0.331); titles and ornaments now all follow energy, no beat pulse.

## Quality pass (2026-12-09)
- Breathe limit 0.006 / >= 10 s for figure, title, ornament (Zeus figure 5 -> 10 s; titles and top ornaments 0.012 -> 0.006). Engine now fades in from black (4 s) and out to black (8 s). See `../kalite-sistemi.md`.
- Loudness gains made non-decreasing for bulutlar, hale-cember, islak, su-akis, spiral; islak, akinti, spiral follow the figure (mercan keeps its own breathe: following shifts the seahorses off the rock). Peak mean 126.3, blown 5.2 % (budget accepted <= 127 / 5.5 %).

- 2026-12-10 (kullanıcı): dalga ve köpük atların kenarındaki yeşil perde kalıntısı noktalar boyandı (`visualizer/notlar/poseidon_yesil_temizle.py`; yedekler `art/kaynak/poseidon/*-yesil-onceki.png`).
