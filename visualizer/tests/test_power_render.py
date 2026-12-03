import unittest

from visualizer.render import iter_frames
from visualizer.scene import Layer
from visualizer.tests.synth import song
from visualizer.tests.test_engine import make_scene, solid
from visualizer.tests.test_render import Recorder

EYES = {"at": [[10, 10], [30, 10]], "radius": [5, 4], "rest": 0.0, "flare": 1.6}
TURNS = {"every_bars": 8, "fade_bars": 1, "gains": [0.7, 1.9]}
MORPH = {"every_bars": 8, "hold_bars": 4, "glide_bars": 1}
DRAW = {"tip": [0, 0], "every_bars": 16, "draw_bars": 4, "faint": 0.3}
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
            layer("late", {"power": {"wake": 0.9}}),
            layer("keeper", {"power": {"wake": 0.0, "keep": 0.8}}),
            layer("runes", {"power": {"wake": 0.5}, "draw": DRAW}),
            layer("columns", {"power": {"wake": 0.9, "unveil": True}, "draw": DRAW}),
            layer("ghoul", {"appear": {"bars": 4}}),
            layer("sword", {"power": {"wake": 0.5, "unveil": {"bars": 4}}, "draw": DRAW}),
        ])
        features = song(60, [(20, 64)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        cls.events = [events for _, _, events in recorder.calls]

    def at(self, seconds):
        return self.events[round(seconds * 30)]

    def test_hands_each_powered_layer_the_level(self):
        full = self.at(6.5)["power"]
        for name in ("water", "throne", "tree", "late", "keeper", "runes"):
            self.assertAlmostEqual(full[name], 1.0, delta=0.01, msg=name)
        self.assertLess(self.at(14)["power"]["water"], 0.5)

    def test_each_layer_wakes_in_its_turn_and_a_keeper_stays_lit(self):
        self.assertLess(self.at(0)["power"]["water"], 0.02)
        self.assertLess(self.at(14)["power"]["late"], 0.02)
        self.assertGreater(self.at(14)["power"]["water"], 0.1)
        self.assertGreaterEqual(self.at(0)["power"]["keeper"], 0.8)

    def test_a_waking_layer_is_drawn_out_of_nothing(self):
        progress = [self.at(t)["draws"]["runes"] for t in (0.0, 3.0, 6.5)]
        self.assertEqual(progress[0][:2], (0.0, 0.0))
        self.assertTrue(0.0 < progress[1][0] < 1.1, progress[1])
        self.assertEqual(progress[1][1], 0.0)  # nothing shows ahead of the stroke
        self.assertGreaterEqual(progress[2][0], 1.1)

    def test_an_unveiled_layer_opens_by_the_bar_through_the_intro(self):
        progress = [self.at(t)["draws"]["columns"][0] for t in (3.0, 6.5, 14.0, 19.9)]
        self.assertTrue(0.0 < progress[0] < progress[1] < progress[2] < progress[3], progress)
        self.assertLess(progress[1], 0.55)  # not whole at the end of the opening
        self.assertGreater(progress[3], 1.0)
        self.assertGreater(self.at(14)["power"]["columns"], 0.1)  # lit while it opens

    def test_unveiled_in_bars_then_held_whole_and_lit_through_the_intro(self):
        self.assertLess(self.at(3.0)["draws"]["sword"][0], 1.1)
        for time in (11.5, 13.0, 16.0):  # where a waking layer is undrawn again
            self.assertGreaterEqual(self.at(time)["draws"]["sword"][0], 1.1, time)
            self.assertAlmostEqual(self.at(time)["power"]["sword"], self.at(time)["power"]["water"],
                                   delta=0.01)

    def test_the_tip_light_goes_out_when_the_stroke_stops(self):
        self.assertGreater(self.at(3.0)["draws"]["runes"][3], 0.5)   # drawing
        self.assertLess(self.at(11.5)["draws"]["runes"][3], 0.05)    # being undrawn

    def test_a_layer_appears_slowly_over_its_bars(self):
        seen = [self.at(t)["appear"]["ghoul"] for t in (0.0, 3.0, 5.0, 12.0)]
        self.assertLess(seen[0], 0.05)
        self.assertTrue(seen[0] < seen[1] < seen[2] < 1.0, seen)
        self.assertEqual(seen[3], 1.0)

    def test_the_opening_sends_pulses(self):
        self.assertEqual(self.at(0)["pulses"], (0.0,))  # sent from the very start
        self.assertEqual(self.at(40)["pulses"], ())

    def test_at_full_force_everything_is_at_its_strongest(self):
        full = self.at(6.5)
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
