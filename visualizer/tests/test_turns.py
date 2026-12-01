import unittest

import numpy as np

from visualizer.colours import Section
from visualizer.engine import Engine
from visualizer.looks import TurnClock
from visualizer.render import iter_frames
from visualizer.scene import Layer
from visualizer.tests.synth import song
from visualizer.tests.test_engine import QUIET, features, make_scene, solid
from visualizer.tests.test_render import Recorder

CONFIG = {"every_bars": 8, "fade_bars": 1, "gains": [1.0, 0.4]}
# A bar is 2 s, so a turn lasts 16 s: they change at 26, 42, 58 and 74 s.
SECTIONS = [Section(10.0, 80.0, 0.5)]


class TurnClockTests(unittest.TestCase):
    def setUp(self):
        self.clock = TurnClock(SECTIONS, CONFIG)

    def test_takes_the_two_gains_in_turn(self):
        for time, gain in ((20.0, 1.0), (34.0, 0.4), (50.0, 1.0), (66.0, 0.4)):
            self.assertAlmostEqual(self.clock.at(time), gain, msg=time)

    def test_changes_over_the_bar_before_the_mark(self):
        self.assertAlmostEqual(self.clock.at(24.0), 1.0)
        self.assertAlmostEqual(self.clock.at(25.0), 0.7)
        self.assertAlmostEqual(self.clock.at(26.0), 0.4)

    def test_as_painted_away_from_the_sections(self):
        clock = TurnClock(SECTIONS, {**CONFIG, "gains": [0.6, 1.8]})
        self.assertEqual(clock.at(0.0), 1.0)
        self.assertAlmostEqual(clock.at(9.0), 0.8)  # half way into the first turn
        self.assertAlmostEqual(clock.at(10.0), 0.6)
        self.assertEqual(clock.at(90.0), 1.0)
        self.assertEqual(TurnClock([], CONFIG).at(30.0), 1.0)

    def test_never_jumps(self):
        # Two sections closer than their fades.
        clock = TurnClock([Section(10.0, 44.0, 0.5), Section(46.5, 80.0, 0.5)],
                          {**CONFIG, "gains": [0.6, 1.8]})
        gains = [clock.at(time) for time in np.arange(0, 90, 1 / 30)]
        self.assertLess(np.abs(np.diff(gains)).max(), 0.08)


def valley():
    """Dark rock with a bright blue river through it."""
    art = solid(320, 180, (30, 40, 70))
    art[80:100, :, :3] = (60, 140, 200)
    return art


class TurnEngineTests(unittest.TestCase):
    def render(self, effects, gain):
        layer = Layer("valley", "image", [valley()], target=(0, 0), effects=effects)
        engine = Engine(make_scene([layer]), (320, 180))
        self.addCleanup(engine.close)
        events = {} if gain is None else {"turns": {"valley": gain}}
        return engine.render(2.0, QUIET, **events).astype(int)

    def test_only_the_water_takes_its_turn(self):
        effects = {"shimmer": {"below_y": 0, "amount": 0.0}, "turns": {**CONFIG, "part": "water"}}
        painted, bright, dim = (self.render(effects, gain) for gain in (None, 1.6, 0.5))
        river, rock = (slice(86, 94), slice(40, 120)), (slice(150, 170), slice(40, 120))
        self.assertGreater(bright[river][..., 2].mean(), painted[river][..., 2].mean() + 30)
        self.assertLess(dim[river][..., 2].mean(), 0.7 * painted[river][..., 2].mean())
        np.testing.assert_allclose(bright[rock], painted[rock], atol=1)
        np.testing.assert_allclose(dim[rock], painted[rock], atol=1)
        # The bright water throws light on its banks.
        bank = (slice(102, 106), slice(40, 120))
        self.assertGreater(bright[bank][..., 2].mean(), painted[bank][..., 2].mean() + 4)

    def test_a_whole_layer_takes_its_turn(self):
        effects = {"turns": CONFIG}
        painted, dim = self.render(effects, None), self.render(effects, 0.5)
        np.testing.assert_allclose(dim[40:60, 40:120], 0.5 * painted[40:60, 40:120], atol=3)

    def test_dims_even_what_shines_past_full(self):
        layer = Layer("valley", "image", [solid(320, 180, (200, 200, 200))], target=(0, 0),
                      blend="screen", effects={"turns": CONFIG, "bass_glow": 1.0})
        engine = Engine(make_scene([layer]), (320, 180))
        self.addCleanup(engine.close)
        loud = features(1.0, energy=1.0)  # the bass doubles the layer's light
        full = engine.render(2.0, loud).astype(int)
        dim = engine.render(2.0, loud, turns={"valley": 0.5}).astype(int)
        np.testing.assert_allclose(dim[40:60, 40:120], 0.5 * full[40:60, 40:120], atol=6)

    def test_dimmed_light_keeps_its_colour(self):
        layer = Layer("valley", "image", [solid(320, 180, (220, 90, 250))], target=(0, 0),
                      blend="screen", effects={"turns": CONFIG, "bass_glow": 1.0})
        engine = Engine(make_scene([layer]), (320, 180))
        self.addCleanup(engine.close)
        loud = features(1.0, energy=1.0)
        dim = engine.render(2.0, loud, turns={"valley": 0.5}).astype(float)[40:60, 40:120]
        red, green, blue = dim.mean(axis=(0, 1))
        self.assertLess(green, 0.5 * blue)  # still violet, not grey

    def test_the_song_drives_the_turns(self):
        recorder = Recorder()
        recorder.scene = make_scene([Layer("valley", "image", [valley()], target=(0, 0),
                                           effects={"turns": {**CONFIG, "gains": [0.6, 1.8]}})])
        features = song(60, [(5, 96)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        gains = [events["turns"]["valley"] for _, _, events in recorder.calls]
        self.assertEqual(gains[0], 1.0)
        self.assertAlmostEqual(gains[round(10 * 30)], 0.6)
        self.assertAlmostEqual(gains[round(26 * 30)], 1.8, places=1)


if __name__ == "__main__":
    unittest.main()
