import json
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from visualizer.audio import SPECTRUM_BANDS, FrameFeatures
from visualizer.engine import Engine
from visualizer.scene import FOG, LOCK, NEBULA, SKY, Scene, load_scene

TENGRI = Path(__file__).resolve().parents[1] / "scenes" / "tengri.json"

EFFECTS = {
    "flow_px": 3.0, "bass_flow_px": 6.0, "bass_glow": 0.22, "star_twinkle": 0.35,
    "eye_breath": 0.08, "breath_period": 7.0, "fog_opacity": 0.18, "kick_glow": 0.45,
    "ring_speed": 900.0, "ring_reach": 120.0, "ring_opacity": 0.35, "staff_glow": 0.3,
}
STILL = {**EFFECTS, "flow_px": 0.0, "bass_flow_px": 0.0, "bass_glow": 0.0,
         "star_twinkle": 0.0, "eye_breath": 0.0, "fog_opacity": 0.0, "kick_glow": 0.0,
         "ring_opacity": 0.0, "staff_glow": 0.0}


def features(level=0.0, kick_age=1000.0, **changes):
    base = FrameFeatures(level, kick_age, level, level,
                         np.full(SPECTRUM_BANDS, level, np.float32))
    return replace(base, **changes)


QUIET = features(0.0)
LOUD = features(1.0, kick_age=0.0)


def small_scene(effects=EFFECTS, image=None):
    if image is None:
        image = np.random.default_rng(3).integers(0, 200, (360, 640, 3), dtype=np.uint8)
    masks = np.zeros((360, 640, 4), dtype=np.uint8)
    masks[:, :, [NEBULA, SKY, FOG]] = 255
    masks[10:40, 100:500, LOCK] = 255
    return Scene(image=image, masks=masks, eye=(320.0, 150.0), iris_radius=30.0,
                 staff=(330.0, 260.0), bead=(320.0, 320.0),
                 spectrum={"inner": 20.0, "outer": 200.0, "half_height": 20.0},
                 effects=effects)


def difference(a, b):
    return np.abs(a.astype(int) - b.astype(int)).max(axis=2)


class EngineTests(unittest.TestCase):
    def engine(self, scene):
        engine = Engine(scene)
        self.addCleanup(engine.close)
        return engine

    def test_orientation(self):
        scene = small_scene(STILL)
        frame = self.engine(scene).render(5.0, QUIET)
        self.assertEqual(frame.shape, (360, 640, 3))
        self.assertEqual(frame.dtype, np.uint8)
        self.assertLessEqual(difference(frame, scene.image).max(), 1)

    def test_locked_pixels_equal_source(self):
        scene = small_scene()
        engine = self.engine(scene)
        locked = scene.masks[:, :, LOCK] == 255
        for t in (0.0, 3.3, 200.0):
            frame = engine.render(t, LOUD, outro=1.0)
            np.testing.assert_array_equal(frame[locked], scene.image[locked])

    def test_same_input_same_frame(self):
        engine = self.engine(small_scene())
        np.testing.assert_array_equal(engine.render(12.3, LOUD), engine.render(12.3, LOUD))

    def test_two_engines_do_not_interfere(self):
        first = self.engine(small_scene())
        before = first.render(2.0, LOUD)
        self.engine(small_scene(STILL)).render(2.0, QUIET)
        np.testing.assert_array_equal(first.render(2.0, LOUD), before)

    def test_ambient_moves(self):
        scene = small_scene()
        engine = self.engine(scene)
        moved = difference(engine.render(1.0, QUIET), engine.render(4.0, QUIET))
        self.assertGreater((moved[scene.masks[:, :, LOCK] == 0] > 2).mean(), 0.2)

    def test_outro_darkens(self):
        engine = self.engine(small_scene(STILL))
        plain = engine.render(1.0, QUIET)[100:].astype(float)
        faded = engine.render(1.0, QUIET, outro=1.0)[100:].astype(float)
        self.assertAlmostEqual(faded.mean() / plain.mean(), 0.6, delta=0.02)

    def test_kick_stays_local(self):
        engine = self.engine(small_scene())
        calm = features(0.0, energy=1.0)
        hit = features(0.0, energy=1.0, kick=1.0, kick_age=0.0)
        changed = difference(engine.render(2.0, hit), engine.render(2.0, calm))
        y, x = np.mgrid[0:360, 0:640] + 0.5
        eye = np.hypot(x - 320, y - 150)
        staff = np.hypot(x - 330, y - 260)
        self.assertGreater(changed[eye < 20].mean(), 5)
        self.assertGreater(changed[staff < 20].mean(), 5)
        self.assertLessEqual(changed[(eye > 120) & (staff > 80)].max(), 1)

    def test_ring_travels_outward(self):
        black = np.zeros((360, 640, 3), np.uint8)
        engine = self.engine(small_scene(
            {**STILL, "ring_opacity": 0.35, "ring_speed": 300.0}, image=black))
        calm = engine.render(2.0, features(0.0, energy=1.0))
        ring = engine.render(2.0, features(0.0, energy=1.0, kick_age=0.15))
        changed = difference(ring, calm)
        self.assertGreater(changed[150, 320 + 75], 10)  # iris 30 + 300 * 0.15
        self.assertLessEqual(changed[150, 320 + 40], 1)

    def test_quiet_section_gates_accents(self):
        engine = self.engine(small_scene())
        np.testing.assert_array_equal(
            engine.render(2.0, replace(LOUD, energy=0.1)),
            engine.render(2.0, replace(QUIET, energy=0.1)))

    def test_spectrum_is_symmetric(self):
        black = np.zeros((360, 640, 3), np.uint8)
        engine = self.engine(small_scene(STILL, image=black))
        bands = np.random.default_rng(4).uniform(0.3, 1.0, SPECTRUM_BANDS).astype(np.float32)
        frame = engine.render(1.0, features(0.0, energy=1.0, spectrum=bands)).astype(int)
        left = frame[290:351, 120:300]
        right = frame[290:351, 340:520][:, ::-1]
        self.assertGreater(left.max(), 100)
        self.assertLessEqual(np.abs(left - right).max(), 2)

    def test_low_band_is_nearest_the_bead(self):
        black = np.zeros((360, 640, 3), np.uint8)
        engine = self.engine(small_scene(STILL, image=black))
        bands = np.zeros(SPECTRUM_BANDS, np.float32)
        bands[0] = 1.0
        frame = engine.render(1.0, features(0.0, energy=1.0, spectrum=bands))
        columns = np.nonzero(frame.max(axis=(0, 2)))[0]
        self.assertGreater(len(columns), 0)
        distance = np.abs(columns + 0.5 - 320)
        self.assertTrue(np.all((distance >= 19) & (distance <= 25)))

    def test_twinkle_picks_points_not_filaments(self):
        picture = Image.new("RGB", (640, 360))
        draw = ImageDraw.Draw(picture)
        draw.rectangle((304, 208, 307, 211), fill=(150, 150, 150))  # one star
        for angle, y in ((0.0, 60), (22.5, 90), (67.5, 60)):  # filaments
            x = 60 if angle < 45 else 480
            run, rise = 120 * np.cos(np.radians(angle)), 120 * np.sin(np.radians(angle))
            draw.line((x, y, x + run, y + rise), fill=(200, 200, 200), width=3)
        image = np.asarray(picture)
        engine = self.engine(small_scene({**STILL, "star_twinkle": 0.35}, image=image))

        frames = np.stack([engine.render(t, QUIET)[:, :, 0] for t in np.arange(0, 6, 0.4)])
        change = np.abs(frames.astype(int) - image[:, :, 0].astype(int))
        lines = image[:, :, 0] == 200
        for x, y in ((60, 60), (60, 90), (480, 60), (180, 60), (171, 136), (526, 171)):
            lines[max(y - 10, 0):y + 11, x - 10:x + 11] = False  # line ends are points
        self.assertLess(change[:, lines].mean(), 1.0)

        star = frames[:, 208:212, 304:308].astype(int)
        self.assertGreater(np.ptp(star.mean(axis=(1, 2))), 30)  # it twinkles
        self.assertLessEqual(np.ptp(star, axis=(1, 2)).max(), 2)  # as one point

    def test_twinkle_leaves_no_dark_patches(self):
        image = np.full((360, 640, 3), 100, np.uint8)
        image[208:212, 304:308] = 150
        engine = self.engine(small_scene({**STILL, "star_twinkle": 0.35}, image=image))
        frames = np.stack([engine.render(t, QUIET)[200:220, 296:316, 0]
                           for t in np.arange(0, 6, 0.4)]).astype(int)
        self.assertGreaterEqual(frames.min(), 98)  # never darker than the sky around it
        self.assertGreater(np.ptp(frames[:, 8:12, 8:12].mean(axis=(1, 2))), 10)

    def test_kick_light_keeps_dark_detail_dark(self):
        image = np.zeros((360, 640, 3), np.uint8)
        image[:, 320:] = 100
        engine = self.engine(small_scene({**STILL, "kick_glow": 0.45}, image=image))
        calm = engine.render(1.0, features(0.0, energy=1.0))
        hit = engine.render(1.0, features(0.0, energy=1.0, kick=1.0, kick_age=0.0))
        changed = difference(hit, calm)
        dark, lit = changed[150, 315], changed[150, 325]
        self.assertTrue(5 < dark < 30, f"dark pixel changed by {dark}")
        self.assertGreater(lit, 1.5 * dark)

    def test_tengri_kick_is_not_a_flash(self):
        config = json.loads(TENGRI.read_text(encoding="utf-8"))
        if not (TENGRI.parent / config["image"]).exists():
            self.skipTest("cover art not present")
        engine = self.engine(load_scene(TENGRI))
        calm = engine.render(60.0, features(0.0, energy=1.0)).astype(float)
        hit = engine.render(60.0, features(0.0, energy=1.0, kick=1.0, kick_age=0.0))
        change = np.abs(hit - calm).mean()
        self.assertGreater(change, 0.1)
        self.assertLessEqual(change, 5.0)


if __name__ == "__main__":
    unittest.main()
