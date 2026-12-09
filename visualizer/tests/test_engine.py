import contextlib
import io
import unittest
from dataclasses import replace

import numpy as np

from visualizer.audio import SPECTRUM_BANDS, FrameFeatures
from visualizer.colours import Colours
from visualizer.engine import Engine
from visualizer.scene import Layer, Scene

SIZE = (320, 180)
ACCENTS = {"kick_glow": 0.6, "ring_speed": 900, "ring_reach": 520, "ring_opacity": 0.5,
           "staff_glow": 0.45, "sparks": 1.0}
NO_ACCENTS = {name: 0.0 if name != "ring_reach" else 520 for name in ACCENTS}


def features(level=0.0, kick_age=1000.0, **changes):
    base = FrameFeatures(level, kick_age, level, level,
                         np.full(SPECTRUM_BANDS, level, np.float32))
    return replace(base, **changes)


QUIET = features(0.0)
LOUD = features(1.0, kick_age=0.0)


def colours(main=(150, 175, 255), hue=0.0, **changes):
    return replace(Colours(np.array(main, float), hue, 1.0), **changes)


def solid(width, height, colour, alpha=255):
    image = np.zeros((height, width, 4), np.uint8)
    image[...] = (*colour, alpha)
    return image


def layer(name, image, target, origin=(0, 0), **more):
    return Layer(name, "image", [image], origin=origin, pivot=origin, target=target, **more)


def noise(width, height):
    image = solid(width, height, (0, 0, 0))
    image[..., :3] = np.random.default_rng(1).integers(0, 150, (height, width, 3))
    return image


def make_scene(layers, titles=None, accents=NO_ACCENTS, anchors=None, bead=(160, 165)):
    if titles is None:
        titles = np.zeros((SIZE[1], SIZE[0], 4), np.uint8)
    anchors = anchors or {"eye": (layers[0].name, (80, 80)), "staff": (layers[0].name, (260, 100))}
    return Scene(SIZE, layers, titles, anchors, 12.0, bead,
                 {"inner": 10, "outer": 100, "half_height": 8}, accents)


def backdrop(image=None):
    return layer("back", noise(*SIZE) if image is None else image, (0, 0))


def difference(a, b):
    return np.abs(a.astype(int) - b.astype(int)).max(axis=2)


class EngineTests(unittest.TestCase):
    def engine(self, scene, size=SIZE):
        engine = Engine(scene, size)
        self.addCleanup(engine.close)
        return engine

    def test_looks_mix_two_paintings_and_fade_them(self):
        red, green = solid(20, 10, (200, 0, 0)), solid(20, 10, (0, 200, 0))
        patch = Layer("patch", "image", [red, green], target=(40, 30), looks={"variants": 2})
        engine = self.engine(make_scene([backdrop(solid(*SIZE, (0, 0, 0))), patch]))

        def seen(**events):
            return engine.render(2.0, QUIET, **events)[35, 50].astype(int)

        np.testing.assert_allclose(seen(), (200, 0, 0), atol=2)
        np.testing.assert_allclose(seen(looks={"patch": (0, 1, 1.0, 1.0)}), (0, 200, 0), atol=2)
        np.testing.assert_allclose(seen(looks={"patch": (0, 1, 0.5, 1.0)}), (100, 100, 0), atol=2)
        np.testing.assert_allclose(seen(looks={"patch": (1, 1, 0.0, 0.5)}), (0, 100, 0), atol=2)

    def test_orientation_and_placement(self):
        base = backdrop()
        patch = layer("patch", solid(20, 10, (250, 10, 10)), (40, 30))
        frame = self.engine(make_scene([base, patch])).render(2.0, QUIET)
        self.assertEqual(frame.shape, (180, 320, 3))
        np.testing.assert_allclose(frame[35, 50], (250, 10, 10), atol=1)
        np.testing.assert_allclose(frame[150, 300], base.images[0][150, 300, :3], atol=1)
        np.testing.assert_allclose(frame[35, 70], base.images[0][35, 70, :3], atol=1)

    def test_hue_turns_only_tinted_layers(self):
        titles = np.zeros((180, 320, 4), np.uint8)
        titles[10:20, 10:40] = (40, 90, 200, 255)
        layers = [backdrop(solid(*SIZE, (0, 0, 0))),
                  layer("tinted", solid(40, 40, (40, 90, 200)), (50, 60), tint=1.0),
                  layer("half", solid(40, 40, (40, 90, 200)), (120, 60), tint=0.5),
                  layer("plain", solid(40, 40, (40, 90, 200)), (200, 60))]
        engine = self.engine(make_scene(layers, titles=titles))
        before = engine.render(1.0, QUIET)
        after = engine.render(1.0, QUIET, colours=colours(hue=25.0))
        luma = np.array([0.2126, 0.7152, 0.0722])
        self.assertGreater(int(after[80, 70, 0]) - int(before[80, 70, 0]), 30)
        self.assertAlmostEqual(float(after[80, 70] @ luma), float(before[80, 70] @ luma), delta=4)
        self.assertTrue(before[80, 140, 0] < after[80, 140, 0] < after[80, 70, 0])
        np.testing.assert_array_equal(after[80, 220], before[80, 220])
        np.testing.assert_array_equal(after[10:20, 10:40], before[10:20, 10:40])
        np.testing.assert_array_equal(
            engine.render(1.0, QUIET, colours=colours(hue=0.0)), before)

    def signs(self):
        """Two drawn symbols, one near the eye (at 80, 80) and one far from it."""
        sprite = np.zeros((40, 40, 4), np.uint8)
        sprite[10:30, 10:30, 3] = 128  # halo
        sprite[18:22, 10:30] = 255  # core
        halo = {"blend": "add", "effects": {"halo": True}}
        layers = [backdrop(solid(*SIZE, (0, 0, 0))), layer("near", sprite, (60, 40), **halo),
                  layer("far", sprite, (240, 120), **halo)]
        return self.engine(make_scene(layers))

    def test_a_symbol_is_a_line_and_a_halo_in_the_songs_colour(self):
        engine = self.signs()
        green = engine.render(1.0, QUIET, colours=colours(main=(20, 200, 40)))
        line, halo = green[60, 80].astype(int), green[53, 80]
        self.assertGreater(line[1], 220)
        self.assertGreater(line[1] - line[0], 120)  # the line takes the colour too
        self.assertLess(line[0], 150)
        np.testing.assert_allclose(halo, (12, 120, 24), atol=2)
        default = engine.render(1.0, QUIET)
        self.assertGreater(default[53, 80, 2], default[53, 80, 1])

    def test_symbols_follow_the_gradient_from_the_eye_outwards(self):
        ramp = np.array([(200, 20, 20), (110, 20, 110), (20, 20, 200)], float)
        frame = self.signs().render(1.0, QUIET, colours=colours(ramp=ramp))
        np.testing.assert_allclose(frame[53, 80], (120, 12, 12), atol=2)
        np.testing.assert_allclose(frame[133, 260], (12, 12, 120), atol=2)

    def test_output_size_scales_canvas(self):
        patch = layer("patch", solid(20, 10, (250, 10, 10)), (40, 30))
        frame = self.engine(make_scene([patch]), (640, 360)).render(0.0, QUIET)
        np.testing.assert_allclose(frame[70, 100], (250, 10, 10), atol=1)
        self.assertEqual(frame[70, 140, 0], 0)

    def test_front_covers_back(self):
        a = layer("a", solid(50, 50, (200, 0, 0)), (0, 0))
        b = layer("b", solid(50, 50, (0, 200, 0)), (25, 0))
        frame = self.engine(make_scene([a, b])).render(0.0, QUIET)
        np.testing.assert_allclose(frame[20, 40], (0, 200, 0), atol=1)
        np.testing.assert_allclose(frame[20, 10], (200, 0, 0), atol=1)

    def test_blend_modes(self):
        back = layer("back", solid(*SIZE, (100, 100, 100)), (0, 0))
        black = layer("black", solid(60, 60, (0, 0, 0)), (0, 0), blend="screen")
        light = layer("light", solid(60, 60, (100, 100, 100), 100), (100, 0), blend="screen")
        added = layer("added", solid(60, 60, (50, 50, 50), 50), (200, 0), blend="add")
        frame = self.engine(make_scene([back, black, light, added])).render(0.0, QUIET)
        self.assertAlmostEqual(int(frame[30, 30, 0]), 100, delta=1)
        self.assertAlmostEqual(int(frame[30, 130, 0]), 161, delta=2)
        self.assertAlmostEqual(int(frame[30, 230, 0]), 150, delta=2)

    def test_motion_and_follow(self):
        leader = layer("leader", solid(20, 20, (0, 0, 220)), (40, 40),
                       motions=[{"kind": "drift", "x": 30, "period": 4}])
        follower = layer("follower", solid(20, 20, (220, 0, 0)), (40, 100), follow="leader")
        frame = self.engine(make_scene([leader, follower])).render(1.0, QUIET)
        self.assertGreater(frame[50, 85, 2], 200)
        self.assertEqual(frame[50, 45, 2], 0)
        self.assertGreater(frame[110, 85, 0], 200)

    def test_rotation_about_pivot(self):
        bar = solid(40, 8, (220, 220, 220))
        turned = layer("bar", bar, (160, 90), origin=(20, 4),
                       motions=[{"kind": "spin", "turn": 4}])
        frame = self.engine(make_scene([turned])).render(1.0, QUIET)
        self.assertGreater(frame[105, 160, 0], 200)
        self.assertEqual(frame[90, 175, 0], 0)

    def test_titles_never_change(self):
        titles = np.zeros((180, 320, 4), np.uint8)
        titles[10:30, 100:220] = (230, 220, 240, 255)
        scene = make_scene([backdrop()], titles=titles, accents=ACCENTS,
                           anchors={"eye": ("back", (160, 30)), "staff": ("back", (160, 20))})
        engine = self.engine(scene)
        for t in (0.0, 3.3, 200.0):
            frame = engine.render(t, LOUD)  # outro fades titles too, so painted-as-is is checked before it
            np.testing.assert_array_equal(frame[10:30, 100:220], titles[10:30, 100:220, :3])

    def test_same_input_same_frame(self):
        engine = self.engine(make_scene([backdrop()], accents=ACCENTS))
        np.testing.assert_array_equal(engine.render(12.3, LOUD), engine.render(12.3, LOUD))

    def test_two_engines_do_not_interfere(self):
        first = self.engine(make_scene([backdrop()], accents=ACCENTS))
        before = first.render(2.0, LOUD)
        self.engine(make_scene([backdrop()])).render(2.0, QUIET)
        np.testing.assert_array_equal(first.render(2.0, LOUD), before)

    def test_kick_light_follows_the_eye(self):
        black = layer("back", solid(*SIZE, (0, 0, 0)), (0, 0),
                      motions=[{"kind": "drift", "x": 40, "period": 4}])
        scene = make_scene([black], accents={**NO_ACCENTS, "kick_glow": 0.6},
                           anchors={"eye": ("back", (80, 80)), "staff": ("back", (260, 100))})
        engine = self.engine(scene)
        hit = features(0.0, energy=1.0, kick=1.0, kick_age=0.0)
        moved = engine.render(1.0, hit).astype(int)  # eye at x = 120
        y, x = np.mgrid[0:180, 0:320] + 0.5
        self.assertGreater(moved[80, 120].max(), 5)
        self.assertGreater(moved[80, 120].max(), moved[80, 80].max())
        self.assertLessEqual(moved[np.hypot(x - 120, y - 80) > 80].max(), 1)

    def test_quiet_energy_gates_accents(self):
        engine = self.engine(make_scene([backdrop()], accents=ACCENTS))
        np.testing.assert_array_equal(
            engine.render(2.0, replace(LOUD, energy=0.1)),
            engine.render(2.0, replace(QUIET, energy=0.1)))

    def test_sparks_rise_with_energy(self):
        engine = self.engine(make_scene([backdrop(solid(*SIZE, (0, 0, 0)))],
                                        accents={**NO_ACCENTS, "sparks": 1.0}), (640, 360))
        calm = engine.render(5.0, QUIET)
        loud = engine.render(5.0, features(0.0, energy=1.0))
        self.assertGreater((loud > 20).sum(), (calm > 20).sum())
        self.assertGreater((calm > 20).sum(), 0)
        self.assertTrue(np.all(loud[:240] == 0))  # only the lower part of the picture
        self.assertFalse(np.array_equal(loud, engine.render(5.5, features(0.0, energy=1.0))))

    def test_spectrum_is_symmetric_and_above_titles(self):
        titles = np.zeros((180, 320, 4), np.uint8)
        titles[150:180, 20:300] = (0, 0, 0, 255)
        engine = self.engine(make_scene([backdrop(solid(*SIZE, (0, 0, 0)))], titles=titles))
        bands = np.random.default_rng(4).uniform(0.4, 1.0, SPECTRUM_BANDS).astype(np.float32)
        frame = engine.render(1.0, features(0.0, energy=1.0, spectrum=bands)).astype(int)
        left = frame[156:175, 60:160]
        right = frame[156:175, 160:260][:, ::-1]
        self.assertGreater(left.max(), 60)
        self.assertLessEqual(np.abs(left - right).max(), 2)

    def test_outro_darkens(self):
        engine = self.engine(make_scene([backdrop()]))
        plain = engine.render(1.0, QUIET).astype(float)
        faded = engine.render(1.0, QUIET, outro=1.0).astype(float)
        self.assertLess(faded.mean(), 0.02 * plain.mean())  # fades to black


if __name__ == "__main__":
    unittest.main()
