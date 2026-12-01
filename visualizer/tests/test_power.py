import unittest
from dataclasses import replace

import numpy as np

from visualizer.colours import find_sections
from visualizer.power import PowerClock, drive, peak, response
from visualizer.tests.synth import BEAT, song

BAR = 4 * BEAT
# Two runs of kicks with a long break between them: 10 to 23.6 s and 40 to 53.6 s.
APART = [(10.0, 32), (40.0, 32)]


def clock(seconds=70.0, runs=APART, **changes):
    features = replace(song(seconds, runs), **changes)
    return PowerClock(features, find_sections(features))


class CurveTests(unittest.TestCase):
    def test_opens_at_full_strength_and_draws_back(self):
        power = clock()
        for time in (0.0, 1.5, 3.0):
            self.assertAlmostEqual(power.at(time), 1.0, msg=time)
        self.assertLess(power.at(9.0 - BAR), 0.9)
        self.assertLess(clock(runs=[(30.0, 32)]).at(12.0), 0.45)

    def test_full_force_at_the_first_entry_and_after_a_long_break(self):
        power = clock()
        for entry in (10.0, 40.0):
            self.assertAlmostEqual(power.at(entry), 1.0, delta=0.01, msg=entry)
            self.assertAlmostEqual(power.at(entry + 3.5 * BAR), 1.0, delta=0.01, msg=entry)
        settled = power.at(10.0 + 7 * BAR)
        self.assertTrue(0.55 < settled < 0.92, settled)

    def test_falls_slowly_through_a_long_break(self):
        power = clock()
        early, middle, late = (power.at(time) for time in (25.0, 30.0, 37.0))
        self.assertGreater(early, 0.5)
        self.assertGreater(early, middle)
        self.assertGreater(middle, late)
        self.assertLess(late, 0.4)

    def test_only_breathes_in_a_short_break(self):
        second = 10.0 + 31 * BEAT + 2 * BAR
        power = clock(runs=[(10.0, 32), (second, 32)])
        gap = [power.at(time) for time in np.arange(10.0 + 31 * BEAT, second, 0.1)]
        self.assertGreater(min(gap), 0.45)
        self.assertAlmostEqual(power.at(second), 0.85, delta=0.02)

    def test_sinks_after_the_last_section(self):
        self.assertLess(clock().at(69.0), 0.4)

    def test_never_jumps(self):
        for runs in (APART, [(10.0, 32), (25.5, 32), (39.5, 40)], [(5.0, 100)], []):
            power = clock(runs=runs)
            levels = [power.at(time) for time in np.arange(0, 70, 1 / 30)]
            self.assertLess(np.abs(np.diff(levels)).max(), 0.05, runs)
            self.assertTrue(0 <= min(levels) and max(levels) <= 1, runs)

    def test_the_loudness_moves_it(self):
        features = song(70, [(10.0, 128)])
        loudness = np.full(features.frames, 0.5)
        loudness[30 * 25:] = 0.1
        power = PowerClock(replace(features, loudness=loudness), find_sections(features))
        self.assertGreater(power.at(22.0), power.at(32.0) + 0.15)


class OpeningPulseTests(unittest.TestCase):
    def test_a_pulse_on_every_beat_before_any_kick(self):
        power = clock()
        self.assertEqual(power.pulses(0.0), (0.0,))
        np.testing.assert_allclose(power.pulses(1.0), [1.0 - 2 * BEAT, 1.0 - BEAT, 1.0], atol=0.01)

    def test_none_born_after_six_seconds_and_those_running_go_on(self):
        power = clock()
        late = power.pulses(8.0)
        self.assertGreaterEqual(min(late), 2.0)
        self.assertEqual(power.pulses(30.0), ())


class ResponseTests(unittest.TestCase):
    def test_a_range_is_as_painted_in_an_ordinary_section(self):
        for level, expected in ((0.0, 0.4), (0.2, 0.4), (0.75, 1.0), (1.0, 1.6), (0.875, 1.3)):
            self.assertAlmostEqual(response(level, (0.4, 1.6)), expected, msg=level)

    def test_peak_only_at_full_force_and_drive_from_the_middle(self):
        self.assertEqual((peak(0.9), peak(1.0)), (0.0, 1.0))
        self.assertEqual((drive(0.5), drive(0.9)), (0.0, 1.0))


if __name__ == "__main__":
    unittest.main()
