import unittest

import numpy as np

from visualizer.engine import Engine
from visualizer.motion import Flight
from visualizer.scene import Layer
from visualizer.tests.test_engine import (QUIET, backdrop, difference, features, layer,
                                          make_scene, solid)

LOUD = features(0.0, energy=1.0, bass=1.0)


def grey(effects, size=(320, 180), colour=(90, 100, 120), image=None):
    image = solid(*size, colour) if image is None else image
    return layer("art", image, (0, 0), effects=effects)


def stripes(width=320, height=180):
    image = solid(width, height, (0, 0, 0))
    image[:, (np.arange(width) // 4) % 2 == 0, :3] = (200, 200, 200)
    return image


class EffectTests(unittest.TestCase):
    def engine(self, *layers):
        engine = Engine(make_scene(list(layers)), (320, 180))
        self.addCleanup(engine.close)
        return engine

    def test_twinkle_moves_stars_only(self):
        image = solid(320, 180, (60, 60, 60))
        image[50:54, 100:104, :3] = 170
        engine = self.engine(grey({"twinkle": 0.35}, image=image))
        frames = np.stack([engine.render(t, QUIET)[..., 0] for t in np.arange(0, 6, 0.4)])
        self.assertGreater(np.ptp(frames[:, 50:54, 100:104].mean(axis=(1, 2))), 20)
        self.assertEqual(np.ptp(frames[:, 100:150, 100:200], axis=0).max(), 0)
        self.assertGreaterEqual(frames[:, 44:60, 94:110].min(), 58)

    def test_iris_turns_inside_its_circle(self):
        image = solid(320, 180, (0, 0, 0))
        image[88:93, 160:200, :3] = 220  # a spoke to the right of the centre
        engine = self.engine(grey({"iris": {"center": [160, 90], "radius": 50, "turn": 4}},
                                  image=image))
        quarter = engine.render(1.0, QUIET)
        self.assertGreater(quarter[115, 160, 0], 150)  # now pointing down
        self.assertLess(quarter[90, 185, 0], 60)
        image[10:20, 10:300, :3] = 99
        outside = self.engine(grey({"iris": {"center": [160, 90], "radius": 50, "turn": 4}},
                                   image=image)).render(1.0, QUIET)
        y, x = np.mgrid[0:180, 0:320] + 0.5
        far = np.hypot(x - 160, y - 90) > 52
        np.testing.assert_array_equal(outside[far], image[far][:, :3])

    def test_blink_covers_the_eye_only(self):
        art = grey({"blink": {"center": [160, 90], "radius": [80, 40]}}, colour=(20, 20, 200))
        art = Layer(**{**art.__dict__, "images": [art.images[0], solid(320, 180, (200, 20, 20))]})
        engine = self.engine(art)
        open_eye = engine.render(0.0, QUIET, blink=0.0)
        shut = engine.render(0.0, QUIET, blink=1.0)
        half = engine.render(0.0, QUIET, blink=0.5)
        np.testing.assert_allclose(open_eye[90, 160], (20, 20, 200), atol=1)
        np.testing.assert_allclose(shut[90, 160], (200, 20, 20), atol=1)
        np.testing.assert_allclose(half[58, 160], (200, 20, 20), atol=3)  # upper lid
        np.testing.assert_allclose(half[90, 160], (20, 20, 200), atol=3)  # still open
        for frame in (shut, half):
            np.testing.assert_allclose(frame[10, 160], (20, 20, 200), atol=1)
            np.testing.assert_allclose(frame[90, 20], (20, 20, 200), atol=1)

    def test_blink_without_closed_image_does_nothing(self):
        engine = self.engine(grey({"blink": {"center": [160, 90], "radius": [80, 40]}}))
        np.testing.assert_array_equal(engine.render(0.0, QUIET, blink=1.0),
                                      engine.render(0.0, QUIET))

    def test_cloth_waves_below_and_left(self):
        image = stripes()
        engine = self.engine(grey({"cloth": {"from_y": 60, "right_x": 200, "amplitude": 6,
                                             "wavelength": 80, "speed": 3.0}}, image=image))
        a, b = engine.render(0.0, QUIET), engine.render(0.5, QUIET)
        self.assertGreater(difference(a, b)[140:, 20:150].mean(), 20)
        for frame in (a, b):
            np.testing.assert_array_equal(frame[:60], image[:60, :, :3])
            np.testing.assert_array_equal(frame[:, 201:], image[:, 201:, :3])

    def test_shimmer_runs_on_the_river_only(self):
        image = solid(320, 180, (60, 60, 60))
        image[100:180, 100:140, :3] = (60, 180, 220)  # river
        image[10:50, 200:240, :3] = (60, 180, 220)  # same colour, above the line
        engine = self.engine(grey({"shimmer": {"below_y": 80, "amount": 0.5}}, image=image))
        changed = difference(engine.render(0.0, LOUD), engine.render(0.7, LOUD))
        self.assertGreater(changed[110:170, 105:135].mean(), 4)
        self.assertEqual(changed[:70].max(), 0)
        self.assertEqual(changed[:, :90].max(), 0)

    def test_pale_shimmer_runs_on_white_water_and_leaves_gold_alone(self):
        image = solid(320, 180, (110, 70, 55))
        image[20:160, 60:100, :3] = (230, 215, 200)  # a waterfall
        image[20:160, 200:240, :3] = (255, 232, 168)  # a lit temple
        engine = self.engine(grey({"shimmer": {"below_y": 0, "amount": 0.9, "pale": True}},
                                  image=image))
        changed = difference(engine.render(0.0, LOUD), engine.render(0.7, LOUD))
        self.assertGreater(changed[30:150, 65:95].mean(), 8)
        self.assertEqual(changed[:, 120:].max(), 0)

    def test_windows_flicker_and_leave_stone_and_falls_alone(self):
        image = solid(320, 180, (110, 70, 55))  # stone
        image[20:160, 60:100, :3] = (230, 215, 200)  # a waterfall
        image[40:140, 200:260, :3] = (255, 196, 96)  # lit windows
        engine = self.engine(grey({"windows": 0.6}, image=image))
        changed = difference(engine.render(0.0, LOUD), engine.render(1.3, LOUD))
        self.assertGreater(changed[45:135, 205:255].mean(), 6)
        self.assertEqual(changed[:, :180].max(), 0)
        self.assertEqual(changed[:, 280:].max(), 0)

    def test_light_wave_travels(self):
        engine = self.engine(grey({"light_wave": {"tip": [0, 90], "amount": 0.18}}))
        a, b = engine.render(0.0, QUIET), engine.render(1.0, QUIET)
        self.assertGreater(difference(a, b).mean(), 4)

    def test_bass_glow_follows_the_bass(self):
        engine = self.engine(grey({"bass_glow": 0.3}))
        calm = engine.render(0.0, features(0.0, energy=1.0)).astype(int)
        loud = engine.render(0.0, LOUD).astype(int)
        self.assertGreater((loud - calm).mean(), 10)
        np.testing.assert_array_equal(
            engine.render(0.0, features(0.0, bass=1.0, energy=0.1)),
            engine.render(0.0, features(0.0, energy=0.1)))

    def test_flare_lifts_light_layers(self):
        # Black-keyed art has alpha equal to its brightest channel; a flare must still lift it.
        flare = features(1.0, energy=1.0, bass=0.0)
        for blend in ("add", "screen"):
            glow = layer("glow", solid(320, 180, (100, 100, 100), alpha=100), (0, 0),
                         blend=blend, motions=[{"kind": "kick_flare", "amount": 0.5}])
            engine = self.engine(backdrop(solid(320, 180, (0, 0, 0))), glow)
            np.testing.assert_allclose(engine.render(0.0, flare)[90, 160], (150, 150, 150), atol=1)

    def test_ripple_moves(self):
        engine = self.engine(grey({"ripple": 3.0}, image=stripes()))
        self.assertGreater(difference(engine.render(0.0, QUIET),
                                      engine.render(4.0, QUIET)).mean(), 5)

    def test_mist_drifts_inside_its_band(self):
        back = backdrop(solid(320, 180, (0, 0, 0)))
        mist = Layer("mist", "mist", [], blend="screen", opacity=0.3,
                     effects={"band": [80, 120]})
        engine = self.engine(back, mist)
        a, b = engine.render(0.0, QUIET), engine.render(9.0, QUIET)
        self.assertGreater(a[80:120].max(), 8)
        self.assertGreater(difference(a, b)[80:120].mean(), 0.5)
        for frame in (a, b):
            self.assertEqual(frame[:60].max(), 0)
            self.assertEqual(frame[140:].max(), 0)

    def test_flyer_only_during_a_flight(self):
        back = backdrop(solid(320, 180, (0, 0, 0)))
        bird = Layer("bird", "flyer", [solid(10, 10, (200, 0, 0)), solid(10, 10, (0, 200, 0))],
                     origin=(5, 5), pivot=(5, 5),
                     effects={"path": {"from": [0, 90], "to": [320, 90], "bob": 10}})
        engine = self.engine(back, bird)
        self.assertEqual(engine.render(0.0, QUIET).max(), 0)
        early = engine.render(0.0, QUIET, flight=Flight(0.25, 0.0, 0.0))
        late = engine.render(0.0, QUIET, flight=Flight(0.75, 1.0, 1.0))
        np.testing.assert_allclose(early[90, 80], (200, 0, 0), atol=1)
        np.testing.assert_allclose(late[100, 240], (0, 200, 0), atol=1)
        self.assertEqual(late[90, 80].max(), 0)

    def test_the_flyer_fades_from_one_pose_to_the_next(self):
        bird = Layer("bird", "flyer", [solid(10, 10, (200, 0, 0)), solid(10, 10, (0, 200, 0))],
                     origin=(5, 5), pivot=(5, 5),
                     effects={"path": {"from": [0, 90], "to": [320, 90], "bob": 0}})
        engine = self.engine(backdrop(solid(320, 180, (0, 0, 0))), bird)
        half = engine.render(0.0, QUIET, flight=Flight(0.5, 0.5, 0.0))
        red, green, _ = half[90, 160]
        self.assertTrue(80 < red < 120 and 80 < green < 120, (red, green))


if __name__ == "__main__":
    unittest.main()
