import unittest

import numpy as np

from visualizer.colours import Section
from visualizer.render import _yields
from visualizer.veins import DrawClock

# A bar is 2 s. Drawings start at 10, 26, 42, 58 and 74 s, each paling over the bar
# before and taking 8 s; between two drawings the painting is whole for 6 s.
SECTIONS = [Section(10.0, 80.0, 0.5)]
DRAW = DrawClock(SECTIONS, {"tip": [0, 0], "every_bars": 8, "draw_bars": 4, "faint": 0.0})
FPS, FRAMES = 10, 1000
CONFIG = {"to": "simsek", "out_seconds": 2.0, "in_seconds": 1.0}


def shown(config=CONFIG):
    return _yields(config, DRAW, SECTIONS, FRAMES, FPS)


def at(share, seconds):
    return share[int(round(seconds * FPS))]


class YieldsTests(unittest.TestCase):
    def test_gives_way_while_the_drawing_is_whole_and_comes_back_as_it_pales(self):
        share = shown()
        self.assertAlmostEqual(at(share, 5.0), 1.0)  # before the section
        self.assertLess(at(share, 23.5), 0.05)  # whole since 18 s
        self.assertGreater(at(share, 26.0), 0.75)  # paled over 24..26 s

    def test_goes_out_slowly_and_comes_back_quickly(self):
        steps = np.diff(shown())
        self.assertGreaterEqual(steps.min(), -1.0 / (CONFIG["out_seconds"] * FPS) - 1e-9)
        self.assertLessEqual(steps.max(), 1.0 / (CONFIG["in_seconds"] * FPS) + 1e-9)
        self.assertGreater(steps.max(), 0.05)  # and it does come back fast somewhere

    def test_a_pattern_keeps_it_through_one_drawing_and_out_through_the_next_two(self):
        share = shown({**CONFIG, "pattern": [False, True, True], "hold": True})
        self.assertGreater(at(share, 23.5), 0.99)  # first drawing: stays
        for seconds in (39.5, 41.0, 43.0, 50.0, 55.5):  # second and third, and between them
            self.assertLess(at(share, seconds), 0.05, seconds)
        self.assertGreater(at(share, 58.5), 0.95)  # back as the third pales (56..58 s)
        self.assertGreater(at(share, 71.5), 0.99)  # fourth drawing: stays again

    def test_without_hold_it_comes_back_between_drawings_that_both_give_way(self):
        share = shown({**CONFIG, "pattern": [False, True, True]})
        self.assertGreater(at(share, 42.0), 0.75)  # paled between the second and third

    def test_shown_away_from_the_sections(self):
        share = shown()
        self.assertAlmostEqual(at(share, 95.0), 1.0)


if __name__ == "__main__":
    unittest.main()
