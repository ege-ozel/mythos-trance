import unittest
from dataclasses import replace

import numpy as np

from visualizer.colours import find_sections
from visualizer.power import PowerClock, drive, peak, presence, response
from visualizer.tests.synth import BEAT, song

BAR = 4 * BEAT
# Two runs of kicks with a long break between them: 10 to 23.6 s and 40 to 53.6 s.
APART = [(10.0, 32), (40.0, 32)]


def clock(seconds=70.0, runs=APART, **changes):
    features = replace(song(seconds, runs), **changes)
    return PowerClock(features, find_sections(features))


class CurveTests(unittest.TestCase):
    def test_opens_from_nothing_to_full_strength_and_draws_back(self):
        power = clock()
        self.assertLess(power.at(0.0), 0.02)
        self.assertLess(power.at(1.5), power.at(3.0))
        self.assertTrue(0.3 < power.at(3.0) < 0.8, power.at(3.0))  # slowly, over six seconds
        for time in (6.0, 6.5, 7.0):
            self.assertAlmostEqual(power.at(time), 1.0, delta=0.01, msg=time)
        self.assertLess(clock(runs=[(30.0, 32)]).at(11.0), 0.9)
        self.assertLess(clock(runs=[(30.0, 32)]).at(12.0), 0.45)

    def test_the_opening_waits_for_the_first_sound(self):
        features = song(70, APART)
        quiet = features.energy.copy()
        quiet[:60] = 0.0  # two silent seconds
        power = PowerClock(replace(features, energy=quiet), find_sections(features))
        self.assertLess(power.at(1.9), 0.02)
        self.assertLess(power.at(5.0), 0.8)
        self.assertAlmostEqual(power.at(8.5), 1.0, delta=0.01)

    def test_climbs_through_the_intro_towards_the_entry(self):
        power = clock(runs=[(30.0, 32)])
        self.assertLess(power.at(12.0), power.at(20.0))
        self.assertLess(power.at(20.0), power.at(28.0))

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


class WakeTests(unittest.TestCase):
    """Layers come awake one by one as the power climbs, and sleep in reverse."""

    def test_in_the_intro_the_early_ones_are_awake_and_the_late_still_asleep(self):
        power = clock(runs=[(30.0, 32)])
        self.assertGreater(power.for_layer(16.0, wake=0.1), 0.15)
        self.assertLess(power.for_layer(16.0, wake=0.9), 0.02)
        self.assertGreater(power.for_layer(29.5, wake=0.9), 0.5)

    def test_all_at_full_in_the_opening_and_at_an_entry(self):
        power = clock()
        for time in (6.5, 10.5):
            self.assertAlmostEqual(power.for_layer(time, wake=0.9), power.at(time),
                                   delta=0.01, msg=time)

    def test_the_late_ones_sleep_first_in_a_long_break(self):
        power = clock()
        self.assertLess(power.for_layer(37.0, wake=0.9), 0.02)
        self.assertGreater(power.for_layer(37.0, wake=0.0), 0.15)

    def test_everything_is_awake_inside_a_section(self):
        power = clock()
        for time in np.arange(10.0 + 8 * BAR, 23.0, 0.5):
            self.assertAlmostEqual(power.for_layer(time, wake=1.0), power.at(time),
                                   delta=0.01, msg=time)

    def test_a_layer_is_drawn_slowly_as_it_wakes(self):
        power = clock(runs=[(30.0, 32)])
        drawn = [power.drawn(time, wake=0.7) for time in np.arange(13.0, 30.0, 0.5)]
        self.assertEqual(drawn[0], 0.0)
        self.assertEqual(drawn[-1], 1.0)
        self.assertTrue(all(b >= a for a, b in zip(drawn, drawn[1:])))
        between = [time for time, part in zip(np.arange(13.0, 30.0, 0.5), drawn) if 0 < part < 1]
        self.assertGreater(len(between) * 0.5, 2.0)  # seconds to watch it drawn

    def test_unveiled_by_the_bar_half_in_eight_and_whole_at_the_entry(self):
        power = clock(runs=[(30.0, 32)])
        begun = power.unveiled(0.0)
        self.assertEqual(begun, 0.0)
        self.assertAlmostEqual(power.unveiled(power.begun + 8 * BAR), 0.5, delta=0.02)
        self.assertLess(power.unveiled(6.0), 0.5)
        self.assertGreater(power.unveiled(29.5), 0.9)
        self.assertEqual(power.unveiled(30.0), 1.0)
        parts = [power.unveiled(t) for t in np.arange(0.0, 31.0, 0.25)]
        self.assertTrue(all(b >= a for a, b in zip(parts, parts[1:])))

    def test_unveiled_in_a_given_number_of_bars(self):
        power = clock(runs=[(30.0, 32)])
        self.assertAlmostEqual(power.unveiled(power.begun + 4 * BAR, bars=8), 0.5, delta=0.02)
        self.assertEqual(power.unveiled(power.begun + 8 * BAR, bars=8), 1.0)
        self.assertEqual(power.unveiled(20.0, bars=8), 1.0)

    def test_a_keeper_never_goes_out(self):
        power = clock()
        for time in np.arange(0.0, 70.0, 0.5):
            self.assertGreaterEqual(power.for_layer(time, wake=0.0, keep=0.8), 0.8 - 1e-9)

    def test_without_a_wake_it_is_the_plain_level(self):
        power = clock()
        for time in (5.0, 16.0, 37.0):
            self.assertEqual(power.for_layer(time), power.at(time))


class ResponseTests(unittest.TestCase):
    def test_nothing_shows_at_no_power(self):
        self.assertEqual((presence(0.0), presence(0.2), presence(1.0)), (0.0, 1.0, 1.0))
        self.assertTrue(0 < presence(0.1) < 1)

    def test_a_range_is_as_painted_in_an_ordinary_section(self):
        for level, expected in ((0.0, 0.4), (0.2, 0.4), (0.75, 1.0), (1.0, 1.6), (0.875, 1.3)):
            self.assertAlmostEqual(response(level, (0.4, 1.6)), expected, msg=level)

    def test_peak_only_at_full_force_and_drive_from_the_middle(self):
        self.assertEqual((peak(0.9), peak(1.0)), (0.0, 1.0))
        self.assertEqual((drive(0.5), drive(0.9)), (0.0, 1.0))


if __name__ == "__main__":
    unittest.main()
