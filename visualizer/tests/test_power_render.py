import unittest

from visualizer.render import iter_frames
from visualizer.scene import Layer
from visualizer.tests.synth import song
from visualizer.tests.test_engine import make_scene, solid
from visualizer.tests.test_render import Recorder

EYES = {"at": [[10, 10], [30, 10]], "radius": [5, 4], "rest": 0.0, "flare": 1.6}
TURNS = {"every_bars": 8, "fade_bars": 1, "gains": [0.7, 1.9]}
MORPH = {"every_bars": 8, "hold_bars": 4, "glide_bars": 1}
VARIANTS = {"every_bars": 8, "glide_bars": 2, "dip": 0.4, "rest": 0.65, "variants": [{}, {}]}


def layer(name, effects, looks=None):
    art = solid(20, 20, (90, 90, 90))
    return Layer(name, "image", [art, art], target=(0, 0), effects=effects, looks=looks)


class PowerRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        recorder = Recorder()
        recorder.scene = make_scene([
            layer("water", {"power": {}, "turns": TURNS}),
            layer("throne", {"power": {}, "eyes": EYES}, MORPH),
            layer("tree", {"power": {}}, VARIANTS),
            layer("calm", {"turns": TURNS, "eyes": EYES}, MORPH),
        ])
        features = song(60, [(20, 64)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        cls.events = [events for _, _, events in recorder.calls]

    def at(self, seconds):
        return self.events[round(seconds * 30)]

    def test_hands_each_powered_layer_the_level(self):
        self.assertEqual(self.at(0)["power"], {"water": 1.0, "throne": 1.0, "tree": 1.0})
        self.assertLess(self.at(14)["power"]["water"], 0.5)

    def test_the_opening_sends_pulses(self):
        self.assertEqual(self.at(0)["pulses"], (0.0,))
        self.assertEqual(self.at(40)["pulses"], ())

    def test_at_full_force_everything_is_at_its_strongest(self):
        full = self.at(0)
        self.assertAlmostEqual(full["turns"]["water"], 1.9)
        self.assertAlmostEqual(full["eyes"]["throne"], 1.6)
        self.assertAlmostEqual(full["looks"]["throne"][2], 1.0)  # the lit painting
        self.assertAlmostEqual(full["looks"]["tree"][3], 1.0)    # not paled

    def test_drawn_back_in_the_intro(self):
        faint = self.at(14)
        self.assertAlmostEqual(faint["turns"]["water"], 1.0)
        self.assertAlmostEqual(faint["eyes"]["throne"], 0.0)
        self.assertAlmostEqual(faint["looks"]["throne"][2], 0.0)
        self.assertAlmostEqual(faint["looks"]["tree"][3], 0.65)

    def test_layers_without_the_effect_keep_their_own_time(self):
        full = self.at(0)
        self.assertEqual((full["turns"]["calm"], full["eyes"]["calm"],
                          full["looks"]["calm"][2]), (1.0, 0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
