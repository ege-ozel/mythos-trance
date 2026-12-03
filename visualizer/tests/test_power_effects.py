import unittest

import numpy as np

from visualizer.engine import Engine
from visualizer.scene import Layer
from visualizer.tests.test_effects import grey
from visualizer.tests.test_engine import QUIET, difference, make_scene, solid
from visualizer.tests.test_turns import valley

FLAT = (slice(40, 140), slice(60, 260))


def block():
    """A bright square in the middle of nothing."""
    image = solid(320, 180, (0, 0, 0))
    image[70:110, 140:180, :3] = (220, 220, 220)
    return image


class PowerEngineTests(unittest.TestCase):
    def engine(self, layer):
        engine = Engine(make_scene([layer]), (320, 180))
        self.addCleanup(engine.close)
        return engine

    def shown(self, engine, level=None, time=1.0, **events):
        if level is not None:
            events["power"] = {"art": level}
        return engine.render(time, QUIET, **events).astype(int)

    def test_dims_when_faint_and_brightens_at_full_without_burning_out(self):
        engine = self.engine(Layer("art", "image", [solid(320, 180, (100, 100, 100))],
                                   target=(0, 0), blend="screen",
                                   effects={"power": {"gain": [0.5, 1.6]}}))
        painted = self.shown(engine)[FLAT].mean()
        self.assertAlmostEqual(self.shown(engine, 0.75)[FLAT].mean(), painted, delta=1)
        self.assertAlmostEqual(self.shown(engine, 0.2)[FLAT].mean(), 0.5 * painted, delta=2)
        full = self.shown(engine, 1.0)[FLAT].mean()
        self.assertGreater(full, 1.3 * painted)
        self.assertLess(full, 1.6 * painted)

    def test_a_light_layer_shows_nothing_at_no_power(self):
        for blend in ("screen", "add"):
            engine = self.engine(Layer("art", "image", [solid(320, 180, (100, 100, 100))],
                                       target=(0, 0), blend=blend,
                                       effects={"power": {"gain": [0.5, 1.6]}}))
            self.assertLess(self.shown(engine, 0.0)[FLAT].mean(), 1, blend)
            self.assertGreater(self.shown(engine, 0.1)[FLAT].mean(), 10, blend)

    def test_a_painted_layer_never_goes_dark_with_the_power(self):
        engine = self.engine(Layer("art", "image", [solid(320, 180, (100, 100, 100))],
                                   target=(0, 0), effects={"power": {"gain": [0.5, 1.6]}}))
        self.assertGreater(self.shown(engine, 0.0)[FLAT].mean(), 40)

    def test_a_layer_that_appears_is_invisible_at_first_and_whole_at_the_end(self):
        engine = self.engine(Layer("art", "image", [solid(320, 180, (100, 100, 100))],
                                   target=(0, 0), effects={"appear": {"bars": 8}}))
        whole = self.shown(engine)[FLAT].mean()
        self.assertLess(self.shown(engine, appear={"art": 0.0})[FLAT].mean(), 2)
        half = self.shown(engine, appear={"art": 0.5})[FLAT].mean()
        self.assertAlmostEqual(half, whole / 2, delta=3)
        self.assertAlmostEqual(self.shown(engine, appear={"art": 1.0})[FLAT].mean(), whole, delta=1)

    def test_a_layer_without_the_effect_ignores_the_level(self):
        engine = self.engine(grey({}))
        np.testing.assert_array_equal(self.shown(engine, 0.0), self.shown(engine))

    def test_a_halo_spreads_around_the_light_at_full(self):
        engine = self.engine(Layer("art", "image", [block()], target=(0, 0), blend="screen",
                                   effects={"power": {"glow": 1.0}}))
        beside = (slice(80, 100), slice(188, 196))
        self.assertLess(self.shown(engine, 0.6)[beside].mean(), 2)
        self.assertGreater(self.shown(engine, 1.0)[beside].mean(), 15)

    def test_the_streams_run_at_full_even_in_silence(self):
        engine = self.engine(grey({"flow": {"tip": [0, 90], "amount": 0.5},
                                   "power": {"flow": [0.2, 1.8]}}))

        def moved(level):
            a, b = (self.shown(engine, level, time) for time in (0.0, 0.4))
            return difference(a, b).mean()

        self.assertGreater(moved(1.0), 2.5 * moved(0.2))

    def test_the_opening_pulses_run_without_a_kick(self):
        engine = self.engine(grey({"flow": {"tip": [0, 90], "amount": 0.5},
                                   "power": {"flow": [0.2, 1.8]}}))
        gain = self.shown(engine, 1.0, pulses=(1 / 6,)) - self.shown(engine, 1.0)
        self.assertGreater(gain[85:95, 140:160].mean(), 25)  # 150 px out by now

    def test_the_pulses_take_the_colour_of_the_flow(self):
        engine = self.engine(grey({"flow": {"tip": [0, 90], "amount": 0.5,
                                            "colour": [255, 150, 40]},
                                   "power": {}}, colour=(70, 70, 70)))
        lit = self.shown(engine, 1.0, pulses=(1 / 6,))[85:95, 140:160]
        self.assertGreater(lit[..., 0].mean(), lit[..., 2].mean() + 6)

    def test_the_water_glints_harder_at_full(self):
        engine = self.engine(Layer("art", "image", [valley()], target=(0, 0),
                                   effects={"shimmer": {"below_y": 0, "amount": 0.4},
                                            "power": {"shimmer": [0.5, 2.5]}}))
        river = (slice(84, 96), slice(20, 300))
        spread = [self.shown(engine, level)[river][..., 2].std() for level in (0.75, 1.0)]
        self.assertGreater(spread[1], 1.4 * spread[0])


if __name__ == "__main__":
    unittest.main()
