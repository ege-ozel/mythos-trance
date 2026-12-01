import unittest

import numpy as np

from visualizer.colours import ColourClock, find_sections
from visualizer.tests.synth import BEAT, colour_config, song


class SectionTests(unittest.TestCase):
    def test_long_gaps_split_and_short_runs_are_ignored(self):
        features = song(120, [(10, 80), (60, 8), (70, 64)])
        sections = find_sections(features)
        self.assertEqual(len(sections), 2)
        np.testing.assert_allclose([sections[0].start, sections[1].start], [10, 70])
        self.assertAlmostEqual(sections[0].end, 10 + 79 * BEAT)
        self.assertAlmostEqual(sections[0].beat, BEAT, places=4)

    def test_a_scene_may_let_short_gaps_pass(self):
        features = song(80, [(10, 64), (10 + 69 * BEAT, 64)])  # five beats of silence
        self.assertEqual(len(find_sections(features)), 2)
        (section,) = find_sections(features, gap_beats=8)
        self.assertAlmostEqual(section.beat, BEAT, places=4)
        config = dict(colour_config(), gap_beats=8)
        self.assertEqual(ColourClock(features, config).sections, [section])

    def test_quiet_kicks_make_no_section(self):
        features = song(60, [(10, 80)], loudness=0.2)
        self.assertEqual(find_sections(features), [])
        self.assertEqual(find_sections(song(30, [])), [])

    def test_eight_bars_do_not_drift_when_kicks_are_missing(self):
        missing = {5, 6, 40, 90, 91, 130, 170}
        features = song(120, [(10, 224)], skip=missing, grid=0.005)
        (section,) = find_sections(features)
        np.testing.assert_allclose([section.start + n * section.phrase for n in range(1, 7)],
                                   [10 + n * 32 * BEAT for n in range(1, 7)], atol=0.1)


class ClockTests(unittest.TestCase):
    def setUp(self):
        # One section of 96 beats from 10 s: violet at 24.0 s, ice blue again at 38.0 s,
        # ends near 51.6 s.
        self.features = song(70, [(10, 96)])
        self.clock = ColourClock(self.features, colour_config())

    def at(self, seconds):
        return self.clock.at(round(seconds * self.features.fps))

    def test_colours_turn_to_violet_and_back_every_eight_bars(self):
        config = colour_config()
        halfway = (np.array(config["ice"]) + np.array(config["violet"])) / 2
        calm = config["calm"][0]
        for seconds, expected, hue in ((5, calm, 12), (11, config["ice"], None),
                                       (24.0, config["violet"], 25), (31.0, halfway, 12.5),
                                       (38.0, config["ice"], 0), (60, calm, 12)):
            now = self.at(seconds)
            np.testing.assert_allclose(now.main, expected, atol=1.5,
                                       err_msg=f"{seconds} s")
            if hue is not None:  # at 11 s the background is still arriving
                self.assertAlmostEqual(now.hue, hue, delta=0.6)
        self.assertAlmostEqual(self.at(5).lively, 0.0)
        self.assertAlmostEqual(self.at(30).lively, 1.0)

    def test_the_colour_never_waits_and_never_jumps_inside_a_section(self):
        red = np.array([self.clock.at(i).main[0] for i in range(12 * 30, 50 * 30)])
        steps = np.abs(np.diff(red))
        self.assertLess(steps.max(), 0.5)
        for second in range(0, 36, 4):  # also well away from the eight bar marks
            self.assertGreater(abs(red[second * 30 + 60] - red[second * 30]), 1.0)

    def test_a_gradient_runs_from_the_bead_to_the_tip_and_slides(self):
        config = colour_config()
        ice, violet = np.array(config["ice"]), np.array(config["violet"])

        def along(seconds, places):
            return self.clock.along(round(seconds * 30), np.array(places, float))

        np.testing.assert_allclose(along(5, [0, 1]), config["calm"], atol=0.5)
        np.testing.assert_allclose(along(24.0, [0, 1]), [violet, ice], atol=1.5)
        np.testing.assert_allclose(along(38.0, [0, 1]), [ice, violet], atol=1.5)
        np.testing.assert_allclose(along(31.0, [0.5]), [ice], atol=1.5)
        for tenth in range(120, 500, 5):  # both colours stay on the motif throughout
            red = along(tenth / 10, np.linspace(0, 1, 11))[:, 0]
            self.assertGreater(np.ptp(red), 30, f"{tenth / 10} s")
        np.testing.assert_allclose(along(30, [0])[0], self.at(30).main)

    def test_kick_colours_loop_every_four_bars_from_the_start_of_a_section(self):
        turquoise, blue, violet, back = colour_config()["flash"]
        bar = 4 * BEAT
        for bars, expected in ((0, turquoise), (1, blue), (2, violet), (3, back),
                               (4, turquoise), (9, blue)):
            np.testing.assert_allclose(self.clock.flash(10 + bars * bar), expected, atol=1.5,
                                       err_msg=f"bar {bars}")
        between = self.clock.flash(10 + 1.5 * bar)
        self.assertTrue(blue[0] < between[0] < violet[0])
        np.testing.assert_allclose(self.clock.flash(2.0), turquoise)
        silent = ColourClock(song(10, []), colour_config())
        np.testing.assert_allclose(silent.flash(5.0), turquoise)

    def test_a_frame_carries_the_gradient(self):
        index = round(20 * 30)
        now = self.clock.at(index)
        np.testing.assert_allclose(
            now.ramp, self.clock.along(index, np.linspace(0, 1, len(now.ramp))))

    def test_a_section_starts_quickly_and_leaves_over_a_bar(self):
        entry = self.at(10.6)
        self.assertGreater(entry.lively, 0.7)
        self.assertGreater(entry.hue, 6)  # the background is slower
        self.assertTrue(0.2 < self.at(51.6 + 0.9).lively < 0.8)


if __name__ == "__main__":
    unittest.main()
