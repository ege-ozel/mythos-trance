import unittest

import numpy as np

from visualizer.colours import Section
from visualizer.looks import LookClock, recolour

PLAIN = {"gamma": 1.0, "strength": 1.0, "fade": 0.0}


def painting(value=(200, 150, 100)):
    return np.full((60, 100, 3), value, np.uint8)


class RecolourTests(unittest.TestCase):
    def test_a_plain_look_keeps_the_painting(self):
        np.testing.assert_array_equal(recolour(painting(), PLAIN, {}), painting())

    def test_gamma_thins_out_faint_strokes_more_than_bright_ones(self):
        art = painting((240, 240, 240))
        art[:, :50] = 60
        out = recolour(art, dict(PLAIN, gamma=1.7), {})
        self.assertLess(out[0, 0, 0] / 60, 0.6)
        self.assertGreater(out[0, 99, 0] / 240, 0.9)

    def test_stops_paint_the_light_in_new_colours(self):
        look = dict(PLAIN, stops=[[0.5, [10, 80, 40]], [1.0, [200, 255, 220]]])
        out = recolour(painting((255, 200, 100)), look, {})
        np.testing.assert_array_equal(out[0, 0], (200, 255, 220))

    def test_kept_places_stay_as_painted(self):
        look = dict(PLAIN, strength=0.5)
        out = recolour(painting(), look, {"keep": [[30, 30, 28, 28]]})
        np.testing.assert_array_equal(out[30, 30], (200, 150, 100))
        np.testing.assert_array_equal(out[30, 95], (100, 75, 50))

    def test_fade_thins_out_what_is_far_from_the_trunks(self):
        look = dict(PLAIN, fade=0.5)
        out = recolour(painting(), look, {"trunks": [[10, 30]], "reach": [60, 60]})
        np.testing.assert_array_equal(out[30, 10], (200, 150, 100))
        self.assertLess(out[30, 99, 0], 120)


CONFIG = {"every_bars": 8, "glide_bars": 2, "dip": 0.4, "rest": 0.65, "variants": [PLAIN] * 3}
# A bar is 2 s: eight bars are 16 s, a change takes 4 s.
SECTIONS = [Section(10.0, 80.0, 0.5), Section(100.0, 140.0, 0.5)]


class LookClockTests(unittest.TestCase):
    def setUp(self):
        self.clock = LookClock(SECTIONS, CONFIG)

    def check(self, time, first, second, share, opacity):
        got = self.clock.at(time)
        self.assertEqual(got[:2], (first, second), time)
        self.assertAlmostEqual(got[2], share, 6, time)
        self.assertAlmostEqual(got[3], opacity, 6, time)

    def test_pale_before_the_first_section(self):
        self.check(0.0, 0, 0, 0.0, 0.65)

    def test_full_inside_a_section(self):
        self.check(18.0, 0, 0, 0.0, 1.0)

    def test_pales_while_the_colour_changes_every_eight_bars(self):
        self.check(26.0, 0, 1, 0.5, 0.4)
        self.check(30.0, 1, 1, 0.0, 1.0)

    def test_the_colours_go_round(self):
        self.check(46.0, 2, 2, 0.0, 1.0)
        self.check(62.0, 0, 0, 0.0, 1.0)

    def test_a_break_is_pale_and_brings_the_next_colour(self):
        self.check(86.0, 1, 1, 0.0, 0.65)
        self.check(90.0, 1, 2, 0.5, 0.4)
        self.check(105.0, 2, 2, 0.0, 1.0)

    def test_without_sections_the_first_colour_rests(self):
        self.assertEqual(LookClock([], CONFIG).at(50.0), (0, 0, 0.0, 0.65))

    def test_opacity_never_jumps(self):
        opacity = np.array([self.clock.at(t)[3] for t in np.arange(0, 160, 1 / 30)])
        self.assertLess(np.abs(np.diff(opacity)).max(), 0.03)


if __name__ == "__main__":
    unittest.main()
