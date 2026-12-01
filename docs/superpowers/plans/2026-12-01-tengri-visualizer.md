# Tengri Visualizer Implementation Plan

> **Eski sürüm.** Yerini [canlı sahne belgesi](2026-12-01-tengri-living-scene.md) aldı.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Render a 7-minute audio-reactive YouTube video of the Tengri cover art, driven by `1.Tengri.wav`.

**Architecture:** `audio.py` analyses the whole track into per-frame features; `scene.py` turns a per-god JSON config into a resized image, masks and points; `engine.py` draws one frame with a fragment shader on an offscreen ModernGL context; `render.py` pipes frames into FFmpeg with the audio.

**Tech Stack:** Python 3.12, numpy, scipy, soundfile, Pillow, moderngl (GLSL 330), imageio-ffmpeg, stdlib `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-01-tengri-visualizer-design.md`

## Global Constraints

- Output: 1920×1080, 30 fps, H.264 video plus the track as AAC audio, full track length (420 s = 12600 frames).
- All dependencies are already installed; install nothing. pytest is not available: tests use `unittest`.
- Test command, from the repo root: `python -m unittest discover -s visualizer/tests -t . -v`
- The audio path is a command-line argument. No personal absolute paths in committed files.
- Cover art stays untracked; every output goes under `visualizer/out/` (ignored).
- Title pixels (lock mask) are identical to the source in every frame.
- Same input gives the same frames.
- Accents follow detected kicks: no fixed BPM grid, no section timestamps in code.
- A kick never flashes the whole screen; its light stays around the eye and staff.
- Do not touch `index.html`, `style.css`, `script.js`.
- Work on branch `feat/tengri-visualizer`; commit per task; do not push. No attribution lines in commits.

## Review Focus

1. Paths with spaces and Turkish letters (`Kuyaş`, `Ülgen`): render succeeds. (Task 4)
2. Mono or 44.1 kHz audio: same kick timing as 48 kHz stereo. (Task 1)
3. Silent or kickless audio: finite values, no phantom kicks. (Task 1)
4. Missing image, missing config key, wrong image size: error names the path, key or sizes. (Task 2)
5. Failed or interrupted encode: no half-written MP4 under the final name. (Task 4)

---

### Task 1: Audio analysis

**Files:**
- Create: `visualizer/__init__.py`, `visualizer/audio.py`, `visualizer/requirements.txt`
- Create: `visualizer/tests/__init__.py`, `visualizer/tests/synth.py`, `visualizer/tests/test_audio.py`
- Modify: `.gitignore` (add `visualizer/out/`, `__pycache__/`)

**Interfaces:**
- Produces:
  - `SPECTRUM_BANDS = 48`
  - `@dataclass(frozen=True) FrameFeatures(kick: float, kick_age: float, bass: float, energy: float, spectrum: np.ndarray)`
  - `@dataclass(frozen=True) AudioFeatures(fps: int, kick, kick_age, bass, energy, spectrum, kick_times)` (numpy arrays), property `frames -> int`, method `at(index: int) -> FrameFeatures`
  - `analyze(samples: np.ndarray, sample_rate: int, fps: int = 30) -> AudioFeatures` (samples `(n,)` or `(n, channels)`)
  - `analyze_file(path: Path, fps: int = 30) -> AudioFeatures`
  - `synth.kick_track(seconds=10.0, sr=48000, period=0.4375, first=0.5) -> (samples, times)`; hits are `0.9*sin(2π·55t)·exp(-t/0.08)` with a 2 ms attack, times up to `seconds - 0.4`

**Pinned values (measured on the real track):**
- Frame count `ceil(n / sample_rate * fps)`; channels averaged.
- Kick: 4th-order Butterworth 35–70 Hz, zero phase. Envelope = square root of the 10 ms moving mean power, sampled every 5 ms. Onset = positive difference. Peaks with height ≥ `max(0.3*p99(onset), 0.10*p98(envelope), 1e-4)`, spacing ≥ 0.34 s.
- `kick_age` = seconds since the latest kick at frame time `i/fps` (a kick counts from the first frame with `time >= kick - 0.5/fps`, age clipped at 0); 1000.0 before the first. `kick = exp(-kick_age / 0.12)`.
- `bass`: 110–300 Hz RMS per frame, 30 ms attack, 200 ms release, divided by track p98, clipped 0..1.
- `energy`: 110–300 Hz RMS, 1.5 s moving average, divided by track p90, clipped 0..1.
- `spectrum`: 4096-sample window centred on the frame, 48 log bands 40 Hz–14 kHz, dB relative to the track p99.5 mapped from [-48, 0] to [0, 1]; `value = max(new, previous * 0.82)`.
- Every normalisation is over the whole track, with a divisor floor of 1e-6.

- [ ] **Step 1:** `git switch -c feat/tengri-visualizer`, then commit the spec and this plan: `docs: add Tengri visualizer spec and plan`.

- [ ] **Step 2: Write the failing tests** in `test_audio.py`

```python
def test_kicks_found_at_known_times(self):
    for sr in (48000, 44100):
        samples, times = kick_track(sr=sr)
        f = analyze(samples, sr)
        self.assertEqual(len(f.kick_times), len(times))
        self.assertLess(np.max(np.abs(f.kick_times - times)), 0.02)

def test_stereo_equals_mono(self):
    samples, _ = kick_track()
    a = analyze(samples, 48000)
    b = analyze(np.column_stack([samples, samples]), 48000)
    np.testing.assert_allclose(a.kick, b.kick)
    np.testing.assert_allclose(a.spectrum, b.spectrum, atol=1e-5)

def test_shapes_and_ranges(self):
    f = analyze(kick_track()[0], 48000)
    self.assertEqual(f.frames, 300)
    self.assertEqual(f.spectrum.shape, (300, 48))
    for a in (f.kick, f.bass, f.energy, f.spectrum):
        self.assertTrue(np.isfinite(a).all() and a.min() >= 0 and a.max() <= 1)

def test_kick_pulse_starts_at_hit_and_decays(self):
    samples, times = kick_track()
    f = analyze(samples, 48000)
    i = int(round(times[3] * 30))
    self.assertGreater(f.kick[i:i + 2].max(), 0.7)
    self.assertLess(f.kick[i + 8], 0.2)
    self.assertEqual(f.kick_age[0], 1000.0)

def test_silence_is_zero_and_finite(self):
    f = analyze(np.zeros(48000 * 5), 48000)
    self.assertEqual(len(f.kick_times), 0)
    for a in (f.kick, f.bass, f.energy, f.spectrum):
        self.assertTrue(np.all(a == 0))

def test_sustained_bass_is_not_a_kick(self):
    t = np.arange(48000 * 10) / 48000
    fade = np.clip(np.minimum(t / 2, (10 - t) / 2), 0, 1)
    f = analyze(0.5 * np.sin(2 * np.pi * 55 * t) * fade, 48000)
    self.assertEqual(len(f.kick_times), 0)

def test_energy_follows_loudness(self):
    t = np.arange(48000 * 20) / 48000
    gain = np.where(t < 10, 0.05, 0.5)
    f = analyze(gain * np.sin(2 * np.pi * 200 * t), 48000)
    self.assertLess(f.energy[60:240].mean(), 0.25)
    self.assertGreater(f.energy[360:540].mean(), 0.8)
```

- [ ] **Step 3:** Run the test command. Expected: FAIL, `visualizer.audio` not found.
- [ ] **Step 4:** Implement `audio.py`; write installed versions into `requirements.txt`.
- [ ] **Step 5:** Run the test command. Expected: PASS.
- [ ] **Step 6:** Commit `feat: add track analysis for the visualizer`.

### Task 2: Scene config and masks

**Files:**
- Create: `visualizer/scene.py`, `visualizer/scenes/tengri.json`, `visualizer/tests/test_scene.py`
- Modify: `visualizer/tests/synth.py` (add `write_scene(directory) -> Path`: a 836×470 dark PNG with one bright block inside a title box, plus its JSON)

**Interfaces:**
- Produces:
  - `NEBULA, SKY, FOG, LOCK = 0, 1, 2, 3`
  - `@dataclass(frozen=True) Scene(image, masks, eye, iris_radius, staff, bead, spectrum, effects)`: `image (H,W,3) uint8`, `masks (H,W,4) uint8`, points `(x, y)` in output pixels, `spectrum` dict `inner/outer/half_height` in output pixels, `effects` dict of floats
  - `load_scene(config_path: Path, image_path: Path | None = None, size: tuple[int, int] = (1920, 1080)) -> Scene`

**`tengri.json`** (all coordinates in source pixels; `image` is relative to the JSON file):

| Key | Value |
| --- | --- |
| `image` | `../../docs/thumbnails-feeling/1.1.1Tengri.png` |
| `source_size` | `[1672, 941]` |
| `points` | `eye [836,333]`, `iris_radius 88`, `staff [863,523]`, `bead [838,886]` |
| `masks.title_boxes` | `[150,8,1525,108]`, `[495,715,1190,848]` |
| `masks.title_threshold` | `0.35` |
| `masks.nebula` | `[[120,110],[640,110],[700,300],[780,520],[600,600],[250,600],[120,420]]`, `[[1550,110],[1030,110],[975,300],[900,520],[1080,620],[1420,620],[1550,420]]` |
| `masks.sky` | `[[0,0],[1672,0],[1672,590],[0,590]]` |
| `masks.fog` | `[[0,610],[1672,610],[1672,770],[0,770]]` |
| `masks.keep_eye` | ellipse `center [836,335]`, `radius [270,115]` |
| `masks.keep_figure` | `[[780,515],[885,505],[890,660],[960,720],[720,720],[790,650]]` |
| `spectrum` | `inner 52`, `outer 520`, `half_height 30` |
| `effects` | `flow_px 3.0`, `bass_flow_px 6.0`, `bass_glow 0.22`, `star_twinkle 0.35`, `eye_breath 0.08`, `breath_period 7.0`, `fog_opacity 0.18`, `kick_glow 0.45`, `ring_speed 900`, `ring_reach 520`, `ring_opacity 0.35`, `staff_glow 0.3` |

`flow_px`, `bass_flow_px`, `ring_speed` and `ring_reach` are already output pixels.

**Mask rules:** image resized with Lanczos. Region edges feathered about 24 output px. `NEBULA` = nebula × (1 − keep_eye) × (1 − keep_figure) × (1 − title boxes). `SKY` = sky × (1 − title boxes). `FOG` = fog × (1 − keep_figure). `LOCK` = pixels inside a title box with luminance ≥ threshold, dilated 3 px, feathered 2 px, with the pre-feather core held at 255.

- [ ] **Step 1: Write the failing tests** using `write_scene`:
  - `test_letters_locked_background_not`: LOCK is 255 at the bright block centre, 0 at a dark pixel in the same box.
  - `test_shapes_are_not_warped`: NEBULA is 0 at the eye centre and inside the figure, > 200 deep inside a nebula polygon.
  - `test_points_scale_to_output`: `eye` equals source eye × `(1920/836, 1080/470)`.
  - `test_missing_image_names_path`: `FileNotFoundError` containing the file name.
  - `test_missing_key_names_key`: delete `points.eye`; `ValueError` containing `points.eye`.
  - `test_wrong_image_size`: override with a 100×100 PNG; `ValueError` containing `100` and `836`.
  - `test_tengri_config` (skip if the art is absent): loads at 1920×1080, NEBULA 0 at the eye, LOCK covers 1–40 % of each title box.
- [ ] **Step 2:** Run the test command. Expected: new tests FAIL.
- [ ] **Step 3:** Implement `load_scene` and write `tengri.json`.
- [ ] **Step 4:** Run the test command. Expected: PASS.
- [ ] **Step 5:** Commit `feat: add Tengri scene config and masks`.

### Task 3: Frame engine and shader

**Files:**
- Create: `visualizer/engine.py`, `visualizer/shaders/quad.vert`, `visualizer/shaders/scene.frag`, `visualizer/tests/test_engine.py`

**Interfaces:**
- Consumes: `Scene`, `FrameFeatures`
- Produces: `Engine(scene: Scene)`, `Engine.render(time: float, features: FrameFeatures, outro: float = 0.0) -> np.ndarray` (`(H,W,3) uint8`, top row first), `Engine.close()`, context manager

**Effects, in shader order.** `gate = smoothstep(0.35, 0.7, energy)` multiplies every reactive term (items 2, 6, 7, 8 and the bass part of 1).
1. Nebula flow: noise offset of `flow_px + bass_flow_px*bass*gate`, times NEBULA. Noise time never wraps (no visible loop).
2. Nebula brightness × `1 + bass_glow*bass*gate*NEBULA`.
3. Stars: local bright points (luminance above its surroundings) modulated by `±star_twinkle` with a per-point phase, times SKY.
4. Eye breath: soft violet-blue light, `eye_breath`, period `breath_period`, within about 2.5 × iris radius.
5. Fog: drifting noise in cool blue-grey, screen blend, at most `fog_opacity`, times FOG.
6. Kick light: `kick_glow*kick * exp(-(d/(1.4*iris))²)` at the eye; `staff_glow*kick` at the staff, soft with about a 40 px radius and zero beyond 80 px.
7. Ring: radius `iris + ring_speed*kick_age`, about 10 px wide, alpha `ring_opacity*exp(-3.5*kick_age)`, faded to zero between `0.75*ring_reach` and `ring_reach` from the eye.
8. Frequency lines: 48 thin lines on each side of the bead, from `inner` to `outer`, low bands nearest the bead, half height `half_height * value`, additive pale blue at 0.7.
9. Outro: colour × `1 - 0.4*outro`.
10. Lock: `mix(colour, unwarped source, LOCK)`.

- [ ] **Step 1: Write the failing tests** with a hand-built 640×360 `Scene` (seeded random image, eye (320,150), iris 30, staff (330,260), ring_reach 120; `QUIET` = all zeros with `kick_age=1000`, `LOUD` = all ones with `kick_age=0`):
  - `test_orientation`: effects zeroed; output equals the source within 1 level.
  - `test_locked_pixels_equal_source`: for t in (0, 3.3, 200) with LOUD and outro 1, locked pixels equal the source exactly.
  - `test_same_input_same_frame`: two calls, identical arrays.
  - `test_ambient_moves`: QUIET at t=1 and t=4 differ in unlocked pixels.
  - `test_kick_stays_local`: kick 1/age 0/energy 1 against QUIET with energy 1: difference > 5 near the eye; ≤ 1 for pixels farther than 120 px from the eye and 80 px from the staff.
  - `test_quiet_section_gates_accents`: LOUD with energy 0.1 equals QUIET with energy 0.1.
  - `test_spectrum_is_symmetric`: bead (320,320), spectrum inner 20, outer 200, half height 20; with image black and only spectrum non-zero, the strip left of the bead mirrors the right within 2 levels.
  - `test_tengri_kick_is_not_a_flash` (skip if the art is absent): kick against no kick, frame mean difference ≤ 5.0 of 255.
- [ ] **Step 2:** Run the test command. Expected: new tests FAIL.
- [ ] **Step 3:** Implement the engine and shaders (`create_standalone_context(require=330)`).
- [ ] **Step 4:** Run the test command. Expected: PASS.
- [ ] **Step 5:** Commit `feat: add shader engine for ambient and reactive effects`.

### Task 4: Render command

**Files:**
- Create: `visualizer/render.py`, `visualizer/README.md` (Turkish: requirements, the four commands, adding another god)
- Create: `visualizer/tests/test_render.py`

**Interfaces:**
- Consumes: `analyze_file`, `load_scene`, `Engine`
- Produces:
  - `iter_frames(engine, features: AudioFeatures, start: int, count: int) -> Iterator[np.ndarray]`: time `i/fps`; `outro` ramps 0→1 over the last 8 s of the track
  - `encode(frames, out_path: Path, audio_path: Path, start_seconds: float, duration: float, size=(1920, 1080), fps=30) -> Path`
  - `main(argv: list[str] | None = None) -> int`
  - `python -m visualizer.render report|still|preview|full --audio PATH [--scene PATH] [--image PATH] [--out PATH]`; `still --at SECONDS [--debug-masks]`; `preview --start SECONDS --seconds 20`

**Pinned behaviour:**
- Features always come from the whole track, so a preview looks exactly like the same moment of the full render.
- Default scene `visualizer/scenes/tengri.json`; default outputs `visualizer/out/tengri_<mode>.mp4|.png`.
- `report` prints, per 10 s: kick count, mean bass, mean energy.
- `--debug-masks` writes the still with each mask channel tinted and the points marked.
- FFmpeg from `imageio_ffmpeg.get_ffmpeg_exe()`: libx264 preset medium CRF 17, yuv420p with BT.709 tags, AAC 320k, `+faststart`. Writes `<name>.partial.mp4`, renames on success, deletes on any failure including Ctrl+C. FFmpeg's stderr goes to a temp file and appears in the error.
- Progress every 300 frames: done/total, frames per second, remaining time.
- Preview length is clipped at the end of the track; a start at or past the end prints a message and returns 2. Console output is UTF-8.

- [ ] **Step 1: Write the failing tests** (6 s `kick_track` WAV and `write_scene`, inside a temp folder `Kuyaş deneme klasörü`, WAV named `Ülgen parçası.wav`):
  - `test_preview_with_turkish_paths`: `main` returns 0 for start 2, seconds 1; `ffmpeg -i` output contains `1920x1080`, `30 fps`, `Audio: aac`, `Duration: 00:00:01.0`.
  - `test_preview_frames_match_full`: `iter_frames(start=60, count=3)` equals frames 60–62 of `iter_frames(start=0, count=63)`.
  - `test_preview_clipped_at_end`: start 5.5, seconds 20 produces 0.5 s.
  - `test_start_past_end`: returns 2, no output file.
  - `test_failed_encode_leaves_nothing`: missing audio raises `RuntimeError`; a frame iterator raising `KeyboardInterrupt` propagates; in both cases neither final nor partial file exists.
- [ ] **Step 2:** Run the test command. Expected: new tests FAIL.
- [ ] **Step 3:** Implement `render.py` and the README.
- [ ] **Step 4:** Run the test command. Expected: PASS.
- [ ] **Step 5:** Commit `feat: add visualizer render command`.

### Task 5: Real track, tuning and 20 s preview

**Files:**
- Modify as needed: `visualizer/scenes/tengri.json`, `visualizer/shaders/scene.frag`

- [ ] **Step 1:** Run `report`. Expected: 21–24 kicks in every 10 s window within 1:00–1:40, 2:10–2:40, 3:10–3:50 and 5:00–6:20; 0 kicks in 2:50–3:00.
- [ ] **Step 2:** Run `still --at 190 --debug-masks`; view it. Masks and points must sit on the nebula, eye, figure, staff, bead and titles. Adjust JSON coordinates.
- [ ] **Step 3:** Render stills at 30 s, 175 s and a kick near 190 s; view each against the spec's "Olmaması gerekenler" list and tune effect values.
- [ ] **Step 4:** Run `preview --start 172 --seconds 20` (break into drop). Record frames per second and the estimated time for 12600 frames.
- [ ] **Step 5:** Check frames extracted from the MP4: titles sharp, eye and figure undistorted. Run the full test command: PASS.
- [ ] **Step 6:** Commit `feat: tune Tengri scene on the real track`.
- [ ] **Step 7:** Send the preview and the render estimate to the user. **Stop until the user approves.**

### Task 6: Full render (only after preview approval)

- [ ] **Step 1:** Run `full` in the background.
- [ ] **Step 2:** Verify with `ffmpeg -i`: 1920x1080, 30 fps, AAC, duration 00:07:00.0x; view frames at 0:10, 3:05, 5:30, 6:55.
- [ ] **Step 3:** Report the file path, size and measured render time.
