# Tengri Living Scene Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the delivered Tengri layer images into a living, audio-reactive 7-minute scene.

**Architecture:** `assets.py` keys the layers and lifts symbols and titles from the cover; `motion.py` turns time and audio into poses and events; `scene.py` reads a layer list from JSON; `engine.py` composites the layers on an offscreen ModernGL context and adds the accents. The render command and audio analysis stay.

**Tech Stack:** Python 3.12, numpy, scipy, Pillow, opencv-python-headless, moderngl (GLSL 330), imageio-ffmpeg, stdlib `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-01-tengri-living-scene-design.md`

## Global Constraints

- Output 1920×1080, 30 fps, H.264 + AAC, full 420 s track.
- Install nothing; tests use `unittest`: `python -m unittest discover -s visualizer/tests -t . -v`
- Layer images stay untracked in `docs/thumbnails-feeling/tengri-katmanlar/`; output goes to `visualizer/out/`.
- Title letter pixels are identical in every frame. Same input gives the same frames.
- No image-wide warping. The eye, figure and titles keep their shape. No full-screen flashing.
- Loop periods differ; the scene never returns to its start as a whole.
- No personal absolute paths in committed files. Do not touch `index.html`, `style.css`, `script.js`.
- Branch `feat/tengri-visualizer`, commit per task, no push, no attribution lines.
- All placements are in cover pixels (canvas 1672×941); the engine scales to the output.

## Review Focus

1. A layer arrives on the wrong background: error names the file and the expected background. (Task 1)
2. A layer arrives as a transparent PNG: its transparency is used as is. (Task 1)
3. Optional layer missing (closed eye, eagle): scene renders without it; required layer missing: error names the file. (Task 3)
4. Moving layers never uncover a gap at the frame edges. (Task 7)
5. A preview from mid-track equals the same frames of the full render, including blinks, eagle passes and spin. (Task 6)

---

### Task 1: Layer assets

**Files:** create `visualizer/assets.py`, `visualizer/tests/test_assets.py`; modify `visualizer/requirements.txt` (add `opencv-python-headless==5.1.0.95`).

**Interfaces (all RGBA arrays are uint8, premultiplied):**
- `load_layer(path: Path, key: str) -> np.ndarray` — `key` is `green`, `black` or `opaque`; a file with real transparency (over 1 % of pixels with alpha < 10) is used as is.
- `split_sprites(rgba, count: int, name: str) -> list[np.ndarray]` — split at empty columns, centred on equal canvases.
- `extract_symbols(cover: np.ndarray, symbols: list[dict]) -> list[np.ndarray]` — symbol dict `{"at": [x, y], "radius": r}`.
- `extract_titles(cover: np.ndarray, boxes: list) -> np.ndarray` — canvas-sized.

**Pinned (measured on the delivered files):**
- Green: `excess = G - max(R, B)`; screen colour = median where excess > 150; `alpha = 1 - excess / median_excess`, below 0.06 → 0, above 0.94 → 1; choke `min(alpha, blur3(erode3(alpha)))`; subtract `(1 - alpha) * screen`; despill `G ≤ max(R, B)`, and within 2 px of transparency `G ≤ 0.45 * (R + B)`. Error `<name>: no green background found` if under 5 % of pixels have excess > 150.
- Black: subtract floor 8, rescale to 255, alpha = max channel. Error `<name>: background is not black` if under 25 % of pixels have max channel < 24.
- Symbols: white top-hat (9 px ellipse) of `min(R,G,B)` > 0.045 inside the disc, dilate 3, `cv2.inpaint` (Telea, radius 4); layer = `clip(cover - inpainted)` times the softened mask, additive.
- Titles: per box `alpha = clip((lum - 0.18) / 0.30)`, keep components (alpha > 0.5) larger than 40 px, grown by 3 px.

- [ ] **Step 1:** `git add` the new spec, this plan and `visualizer/katman-talimatlari.md`; commit `docs: add living scene design, plan and layer guide`.
- [ ] **Step 2: Failing tests** (synthetic images built in the test):

```python
def test_green_removed_without_fringe(self):
    a = load_layer(green_square_png, "green")       # dark blue square, soft edge, on (3, 249, 2)
    self.assertEqual(a[0, 0, 3], 0); self.assertEqual(a[50, 50, 3], 255)
    edge = (a[..., 3] > 0) & (a[..., 3] < 255)
    self.assertTrue(np.all(a[edge, 1].astype(int) <= a[edge, :3].max(axis=1)))
def test_wrong_background_names_file(self):         # white PNG, both keys
    for key in ("green", "black"):
        with self.assertRaisesRegex(ValueError, "beyaz.png"): load_layer(white_png, key)
def test_transparent_png_used_as_is(self):
    np.testing.assert_array_equal(load_layer(transparent_png, "green")[..., 3], expected_alpha)
def test_black_layer_floor(self):                    # background 5 -> 0, bright dot stays > 200
def test_split_four_sprites(self):                   # 4 blobs -> 4 equal shapes; 3 blobs -> ValueError "expected 4"
def test_symbol_lifted(self):                        # white cross on blue noise: layer bright on the cross, 0 outside radius
def test_titles_keep_exact_pixels(self):             # where alpha == 255, titles[..., :3] == cover; speckles < 40 px dropped
```

- [ ] **Step 3:** Run tests: FAIL. Implement. Run: PASS. Commit `feat: key layers and lift symbols and titles`.

### Task 2: Motion and events

**Files:** create `visualizer/motion.py`, `visualizer/tests/test_motion.py`; modify `visualizer/audio.py`.

**Interfaces:**
- `audio.gate(energy)` = smoothstep(0.35, 0.7); `AudioFeatures.drive` = cumulative `gate(energy) / fps`; `FrameFeatures.drive: float = 0.0`.
- `Pose(dx=0, dy=0, scale=1, angle=0, squeeze=1, brightness=1)`; `pose(motions: list[dict], time: float, features: FrameFeatures) -> Pose`
- `blink_closure(features: AudioFeatures, min_gap: float = 12.0) -> np.ndarray` (per frame, 0..1)
- `flights(features, every: float = 45.0, duration: float = 14.0) -> list[tuple[float, float]]`
- `flight_at(passes, time) -> Flight | None`, `Flight(progress: float, frame: int, bob: float)`

**Motion kinds** (`{"kind": ..., ...}`): `drift` (x, y, period, phase): offset × sin(2π(t/period + phase)); `breathe` (amount, period, phase): scale; `sway` (degrees, period, phase): angle; `spin` (turn, boost): angle = 360·(t + boost·drive)/turn; `flip` (period): squeeze = cos, magnitude ≥ 0.04; `bass_lift` (px): dy = −px·bass·gate; `kick_flare` (amount) and `energy_glow` (amount): brightness. Several motions combine (offsets and angles add, scales multiply).

**Events:** blinks only where energy < 0.35, at least `min_gap` apart, 0.35 s each (0.14 close, 0.07 shut, 0.14 open). Passes start where energy < 0.5, at least `every` apart, end before the track does. Wing frames cycle 0,1,2,3,2,1 at 5 per second, holding frame 2 for the middle third of a pass.

- [ ] **Step 1: Failing tests:** each kind at known times (`spin` with turn 40 at t=10 → 90°; boost adds `boost*drive`); unknown kind raises `ValueError` naming it; `test_blinks_only_in_calm` (loud track → all zero; quiet 60 s → ≥2 blinks ≥12 s apart reaching 1.0); `test_flights_spaced_and_inside_track`; `test_same_input_same_events`; `drive` is 0 for silence and non-decreasing.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS. Commit `feat: add layer motion and scene events`.

### Task 3: Layered scene format

**Files:** rewrite `visualizer/scene.py`, `visualizer/scenes/tengri.json`, `visualizer/tests/test_scene.py`; modify `visualizer/tests/synth.py` (`write_scene` writes a small layered scene).

**Interfaces:**
- `Layer(name, kind, images: list[np.ndarray], scale, origin: (x, y), target: (x, y), blend, opacity, motions: list, follow: str | None, effects: dict)`; kinds `image`, `mist`, `flyer`; `origin` in the layer's pixels maps to `target` in canvas pixels.
- `Scene(canvas: (w, h), layers: list[Layer] (back to front), titles: np.ndarray, anchors: dict[str, tuple[str, tuple]], iris_radius, bead, spectrum: dict, accents: dict)`
- `load_scene(config_path: Path, layers_dir: Path | None = None) -> Scene`; a layer with `"optional": true` and no file is skipped with a printed note; `"extract": "symbols"` expands into one layer per symbol; `follow` takes the other layer's offset, scale and angle.

**`tengri.json`, back to front** (scale; origin → target; key; blend):

| Layer | Placement | Motion and effects |
| --- | --- | --- |
| 01-gok | 1.12; (836,470)→(836,470); opaque | sway 2°/120 s; energy_glow 0.10; twinkle 0.35 |
| 02-nebula-sol | 0.80; (360,430)→(375,370); black, screen | sway 1.2°/23 s about the arm tip (layer 900,805); travelling light 0.18; bass glow 0.30 |
| 03-nebula-sag | 0.80; (1310,430)→(1297,370); black, screen | same with period 31 s, tip (layer 760,805) |
| symbols (16) | at their cover positions; additive | wheels spin, turn 24–40 s, boost 1.5; runes flip 9–15 s; drift 4 px 11–17 s; kick_flare 0.5 |
| 04-goz (+ closed, optional) | 0.50; (836,463)→(836,335); black, screen | breathe 1.5 %/7 s; iris radius 150 turns in 40 s; blink inside ellipse (835,465) r (400,170) |
| 05-dag-uzak | 1.05; (836,780)→(836,672); green | drift 6 px/47 s; breathe 0.5 %/29 s; bass_lift 2 |
| mist | band y 640–720, opacity 0.14 | moving noise |
| 07-bulutlar | 1.08; (836,500)→(836,610); black, screen, opacity 0.8 | drift 45 px/53 s; soft noise ripple 3 px |
| 11-kartal (flyer, optional) | 0.30; path x −150→1822, y 510 ± 40; green; 4 sprites | passes from `flights` |
| 06-dag-orta | 1.05; (836,941)→(836,945); green | drift 10 px/37 s; breathe 1 %/41 s; bass_lift 4; river shimmer where B>170, G>110, R<150 below y 740 |
| mist | band y 760–860, opacity 0.12 | moving noise |
| 10-dag-on | 1.08; (836,941)→(836,950); green | drift 18 px/31 s; breathe 1.8 %/43 s; bass_lift 6 |
| 08-tepe | 0.66; (845,941)→(850,943); green | drift 3 px/37 s; breathe 0.6 %/41 s |
| 09-saman | 0.19; (775,915)→(838,696); green; follow 08-tepe | cloak wave 20 px below layer y 300, left of x 975 |

Anchors: `eye` = (04-goz, (836,463)), `staff` = (09-saman, (1042,70)). `iris_radius` 75, bead (838,886), spectrum inner 52 / outer 520 / half_height 30, accents `kick_glow 0.6, ring_speed 900, ring_reach 520, ring_opacity 0.5, staff_glow 0.45, sparks 1.0`. Title boxes `[150,8,1525,108]`, `[495,724,1190,848]`, `[170,850,1505,938]`. Symbol positions, radii and kinds (x, y, r): spin (558,147,40) (1132,148,40) (318,399,32) (567,491,28) (1127,429,23) (1114,491,28) (355,309,26) (403,435,30) (1323,309,28) (609,599,20); flip (285,243,24) (1379,245,24) (1249,381,22) (551,429,18) (509,441,17) (1364,581,26).

- [ ] **Step 1: Failing tests:** layer order and count; `follow` resolved; optional missing layer skipped (note printed), required missing raises `FileNotFoundError` naming it; missing key raises `ValueError` naming layer and key; unknown `follow` raises; `test_tengri_scene_loads` (skip without art): 16 symbol layers, anchors resolve.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS. Commit `feat: describe the scene as layers`.

### Task 4: Compositor and accents

**Files:** rewrite `visualizer/engine.py`, `visualizer/tests/test_engine.py`; create `visualizer/shaders/layer.vert`, `layer.frag`, `post.frag`; delete `shaders/scene.frag`.

**Interfaces:** `Engine(scene, size=(1920, 1080))`; `render(time, features, outro=0.0, blink=0.0, flight=None) -> np.ndarray`; context manager.

**Behaviour:** layers drawn in order with premultiplied blending (`normal`: ONE, ONE_MINUS_SRC_ALPHA; `screen`: ONE, ONE_MINUS_SRC_COLOR) into a 16-bit float target. Post pass: kick light and ring at the `eye` anchor as it moves, staff light at `staff` (same formulas as the previous shader), sparks rising below canvas y 750 with density ∝ gate, outro ×(1 − 0.4·outro), then titles, then the spectrum lines around the bead.

- [ ] **Step 1: Failing tests** (synthetic scene): orientation and placement within 1 px; order (front covers back); screen with black changes nothing; title pixels with alpha 255 equal the source at t = 0, 3.3, 200 with loud features; deterministic; two engines do not interfere; kick light follows a drifting eye anchor and stays local; quiet energy gates all accents; spectrum symmetric; outro darkens.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS. Commit `feat: composite layers with moving accents`.

### Task 5: Layer effects

**Files:** modify `layer.frag`, `engine.py`; reuse `stars.py`; create `visualizer/tests/test_effects.py`.

**Effects:** `twinkle` (star map), `iris` rotation inside a feathered circle, `blink` (closed image wipes in from top and bottom inside the ellipse), `cloth`, `shimmer`, `light_wave`, `bass_glow`, `ripple`, mist layers, flyer sprites.

- [ ] **Step 1: Failing tests,** one per effect, each asserting both halves: the target region changes over time (or with its driver) and pixels outside the region do not. Specific: iris leaves pixels beyond radius untouched; blink 0 shows the open image, 1 shows the closed one inside the ellipse only; cloth leaves pixels above the start line and right of the limit untouched; flyer absent when `flight` is None and its x follows `progress`.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS. Commit `feat: add per-layer effects`.

### Task 6: Render command

**Files:** modify `visualizer/render.py`, `visualizer/tests/test_render.py`, `visualizer/README.md`.

**Behaviour:** `iter_frames` computes blinks and passes once from the whole track. `still --debug-masks` and `--image` are replaced by a `layers` mode (`--layers DIR`) that writes `visualizer/out/layers_check.png` (each keyed layer on magenta with an enlarged edge) and lists missing files.

- [ ] **Step 1: Failing tests:** mid-track frames equal full-render frames with a track that has a blink and a pass; `layers` lists a missing file and exits 0; the Turkish-path, clipping, failed-encode and open-file tests still pass.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS. Commit `feat: render the layered scene`.

### Task 7: Real layers, tuning, 20 s preview

- [ ] **Step 1:** Run `layers`; inspect edges at full zoom for green or black fringes.
- [ ] **Step 2:** Render stills at 30 s, 175 s, 190 s (kick), one blink and one eagle pass; compare with the spec's "Olmaması gerekenler"; tune JSON values.
- [ ] **Step 3:** Check edge gaps: for 24 times across each motion period, no frame-edge pixel shows the clear colour (render with a magenta clear colour).
- [ ] **Step 4:** Render `preview --start 172 --seconds 20`; measure that every moving layer changes between frames 2 s apart and titles do not; record fps and the full-render estimate in the ledger.
- [ ] **Step 5:** Run tests, commit `feat: tune the living Tengri scene`, send the preview. **Stop until the user approves.**

### Task 8: Full render (only after preview approval)

- [ ] **Step 1:** Run `full` in the background; verify 1920x1080, 30 fps, AAC, 07:00; view frames at 0:10, 3:05, 5:30, 6:55; report path, size and time.
