import unittest

import numpy as np

from visualizer.colours import Section
from visualizer.engine import Engine
from visualizer.render import iter_frames
from visualizer.scene import Layer
from visualizer.tests.synth import song
from visualizer.tests.test_engine import QUIET, backdrop, make_scene, solid
from visualizer.tests.test_render import Recorder
from visualizer.veins import DrawClock, drawing_order


def veins():
    """A vein from the left edge to the right, with a hook back towards its root."""
    art = np.zeros((90, 200, 4), np.uint8)
    for rows, columns in ((slice(69, 72), slice(10, 180)), (slice(10, 72), slice(177, 180)),
                          (slice(10, 13), slice(30, 180))):
        art[rows, columns] = (120, 180, 250, 250)
    return art


class DrawingOrderTests(unittest.TestCase):
    def test_veins_are_drawn_outward_along_themselves(self):
        order = drawing_order(veins(), (10, 70)).astype(int)
        self.assertEqual(order.shape, (90, 200, 3))
        along = [order[70, x, 0] for x in (12, 60, 120, 176)]
        self.assertEqual(along, sorted(along))
        self.assertLess(along[0], 15)
        # The end of the hook lies close to the root but far along the vein.
        self.assertGreater(order[11, 32, 0], order[70, 120, 0])
        self.assertGreater(order[11, 32, 0], 200)

    def test_marks_where_the_veins_run(self):
        order = drawing_order(veins(), (10, 70))
        self.assertGreater(order[70, 100, 1], 150)
        self.assertEqual(order[40, 100, 1], 0)
        self.assertGreater(order[70, 100, 2], order[64, 100, 2])  # a halo that falls off

    def test_a_painting_without_veins_is_drawn_by_distance(self):
        order = drawing_order(solid(60, 20, (40, 40, 40)), (0, 10)).astype(int)
        self.assertLess(order[10, 2, 0], order[10, 30, 0])
        self.assertLess(order[10, 30, 0], order[10, 58, 0])


CONFIG = {"tip": [10, 70], "every_bars": 8, "draw_bars": 4, "faint": 0.12}
# A bar is 2 s: a drawing starts every 16 s and takes 8.
SECTIONS = [Section(10.0, 80.0, 0.5)]


class DrawClockTests(unittest.TestCase):
    def setUp(self):
        self.clock = DrawClock(SECTIONS, CONFIG)

    def test_whole_between_drawings(self):
        for time in (0.0, 7.9, 18.5, 23.9, 100.0):
            self.assertGreaterEqual(self.clock.at(time)[0], 1.1, time)
        self.assertGreaterEqual(DrawClock([], CONFIG).at(30.0)[0], 1.1)

    def test_pales_over_the_bar_before_then_draws(self):
        before, level = self.clock.at(9.0)
        self.assertLess(before, 0)
        self.assertAlmostEqual(level, 0.56)
        self.assertEqual(self.clock.at(10.0), (0.0, 0.12))
        self.assertAlmostEqual(self.clock.at(14.0)[0], 0.55)
        self.assertAlmostEqual(self.clock.at(30.0)[0], 0.55)  # again eight bars later

    def test_repeats_within_a_section_can_pale_less(self):
        clock = DrawClock(SECTIONS, {**CONFIG, "faint_repeat": 0.35})
        self.assertEqual(clock.at(10.0), (0.0, 0.12))  # the section's own entry
        self.assertAlmostEqual(clock.at(25.0)[1], 0.675)  # halfway down to the repeat
        self.assertEqual(clock.at(26.0), (0.0, 0.35))

    def test_tip_colours_take_turns_drawing_by_drawing(self):
        gold, white = [255, 219, 122], [255, 250, 238]
        clock = DrawClock(SECTIONS, {**CONFIG, "tip_colours": [gold, white]})
        # Drawings start at 10, 26 and 42 s.
        self.assertEqual([clock.at(time)[2] for time in (14.0, 30.0, 46.0)], [gold, white, gold])
        for resting in (9.0, 20.0):  # paling before a drawing, and whole after it
            self.assertEqual(len(clock.at(resting)), 2, resting)

    def test_the_video_opens_with_a_quick_drawing(self):
        clock = DrawClock(SECTIONS, {**CONFIG, "opening": {"seconds": 2.0, "faint": 0.5}})
        self.assertEqual(clock.at(0.0), (0.0, 0.5))
        self.assertAlmostEqual(clock.at(1.0)[0], 0.55)
        self.assertGreaterEqual(clock.at(2.0)[0], 1.1)

    def test_a_full_entry_is_drawn_faster_and_pales_less(self):
        # The second section follows after a long break, the third after a short one.
        sections = [Section(10.0, 24.0, 0.5), Section(60.0, 74.0, 0.5), Section(78.0, 92.0, 0.5)]
        clock = DrawClock(sections, {**CONFIG, "entry": {"bars": 2, "faint": 0.6}})
        for start in (10.0, 60.0):
            self.assertEqual(clock.at(start), (0.0, 0.6), start)
            self.assertAlmostEqual(clock.at(start + 2.0)[0], 0.55, msg=start)
            self.assertGreaterEqual(clock.at(start + 4.0)[0], 1.1)
        self.assertEqual(clock.at(78.0), (0.0, 0.12))

    def test_never_blinks(self):
        shown = []
        for time in np.arange(0, 90, 1 / 30):
            progress, level = self.clock.at(time)
            shown.append(1.0 if progress >= 1.1 else level)
        steps = np.diff(shown)
        self.assertGreater(steps.min(), -0.03)  # it only fades out gently


class DrawEngineTests(unittest.TestCase):
    def test_shows_only_what_has_been_drawn(self):
        layer = Layer("veins", "image", [veins()], target=(20, 20), blend="screen",
                      effects={"draw": CONFIG})
        engine = Engine(make_scene([backdrop(solid(320, 180, (0, 0, 0))), layer]), (320, 180))
        self.addCleanup(engine.close)

        def seen(**events):
            return engine.render(2.0, QUIET, **events).astype(int)

        whole = seen()
        np.testing.assert_array_equal(seen(draws={"veins": (2.0, 0.12)}), whole)
        half = seen(draws={"veins": (0.4, 0.12)})
        near, far = (90, 50), (31, 60)  # row, column: by the root and at the hook's end
        np.testing.assert_allclose(half[near], whole[near], atol=2)
        self.assertLess(half[far][2], 0.3 * whole[far][2])

    def test_the_tip_light_takes_the_colour_of_the_drawing(self):
        progress = 0.4
        when = drawing_order(veins(), (10, 70))[70, 10:180, 0] / 255
        column = 10 + int(np.argmin(np.abs(when - (progress - 0.012))))  # on the long vein
        layer = Layer("veins", "image", [veins()], target=(20, 20), blend="screen",
                      effects={"draw": CONFIG})
        engine = Engine(make_scene([backdrop(solid(320, 180, (0, 0, 0))), layer]), (320, 180))
        self.addCleanup(engine.close)

        def shown(drawn):
            frame = engine.render(2.0, QUIET, draws={"veins": drawn})
            return frame.astype(int)[70 + 20, column + 20]

        red, _, blue = shown((progress, 0.12, [255, 190, 40]))
        self.assertGreater(red, blue + 60)
        red, _, blue = shown((progress, 0.12))
        self.assertGreater(blue, red)  # blue-white unless told otherwise, and again after gold

    def test_the_song_drives_the_drawing(self):
        recorder = Recorder()
        recorder.scene = make_scene([Layer("veins", "image", [veins()], target=(0, 0),
                                           effects={"draw": CONFIG})])
        features = song(40, [(5, 64)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        draws = [events["draws"]["veins"] for _, _, events in recorder.calls]
        self.assertGreaterEqual(draws[0][0], 1.1)
        self.assertLess(draws[round(7 * 30)][0], 0.5)


if __name__ == "__main__":
    unittest.main()
