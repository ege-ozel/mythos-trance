import unittest
from dataclasses import replace

import numpy as np

from visualizer.colours import ColourClock, Section
from visualizer.motif import Motif, drawing
from visualizer.tests.synth import BEAT, colour_config, song

BAR = 4 * BEAT
NAMES = ("ram_horn", "eye", "tree", "wolf_mouth", "ram_horn")


class TimelineTests(unittest.TestCase):
    sections = [Section(30.0, 60.0, BEAT), Section(67.0, 90.0, BEAT),
                Section(150.0, 180.0, BEAT)]

    def at(self, time):
        return drawing(self.sections, time)

    def test_empty_until_it_is_drawn_into_the_first_section(self):
        self.assertEqual(self.at(10.0), (0.0, 0.0, False))
        share, level, pen = self.at(30.0 - 2 * BAR)
        self.assertTrue(0.2 < share < 0.8)
        self.assertEqual((level, pen), (1.0, True))
        self.assertEqual(self.at(29.95), (1.0, 1.0, False))
        self.assertEqual(self.at(45.0), (1.0, 1.0, False))

    def test_a_short_break_still_fades_and_redraws(self):
        share, level, _ = self.at(60.0 + 0.5 * BAR)
        self.assertEqual(share, 1.0)
        self.assertTrue(0.2 < level < 0.8)
        share, _, pen = self.at(64.0)
        self.assertTrue(0.0 < share < 1.0 and pen)
        self.assertEqual(self.at(66.95), (1.0, 1.0, False))

    def test_a_long_break_holds_the_finished_motif(self):
        self.assertEqual(self.at(120.0), (1.0, 1.0, False))

    def test_lines_retract_after_the_last_section(self):
        first, second = self.at(180.0 + 2 * BAR)[0], self.at(180.0 + 6 * BAR)[0]
        self.assertTrue(1.0 > first > second > 0.0)
        self.assertEqual(self.at(180.0 + 8 * BAR + 0.1), (0.0, 0.0, False))

    def test_no_sections_no_motif(self):
        self.assertEqual(drawing([], 12.0), (0.0, 0.0, False))


class MotifTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # One section from 20 s to about 61 s, violet from about 34 s to 48 s.
        cls.features = song(80, [(20, 96)])
        cls.clock = ColourClock(cls.features, colour_config())
        cls.motif = Motif(cls.features, cls.clock, NAMES, (960, 1017), (1920, 1080),
                          (1920, 1080))

    def test_draws_no_spectrum_lines_behind_the_motif(self):
        # The same loudness under every motif, spread differently within each.
        rising = np.concatenate([np.linspace(0, 1, len(part)) for part in
                                 np.array_split(np.arange(48), len(NAMES))]).astype(np.float32)
        falling = np.concatenate([part[::-1] for part in np.array_split(rising, len(NAMES))])
        frames = []
        for values in (rising, falling):
            heard = replace(self.features, spectrum=np.tile(values, (self.features.frames, 1)))
            motif = Motif(heard, self.clock, NAMES, (960, 1017), (1920, 1080), (1920, 1080))
            frames.append(self.frame(30.0, motif=motif)[0].astype(int))
        self.assertLessEqual(np.abs(frames[0] - frames[1]).max(), 1)

    def frame(self, seconds, level=60, motif=None, size=(1920, 1080)):
        plain = np.full((size[1], size[0], 3), level, np.uint8)
        return (motif or self.motif).apply(plain, round(seconds * 30)), plain

    def light(self, seconds):
        """What the motif adds over its own darkened background."""
        out, _ = self.frame(seconds, level=0)
        return out[900:].astype(float)

    def test_only_the_bottom_band_changes_and_the_input_is_kept(self):
        out, plain = self.frame(25.0)
        np.testing.assert_array_equal(out[:900], plain[:900])
        self.assertTrue((plain == 60).all())
        self.assertGreater(out[980:1050].max(), 150)

    def test_mirrored_about_the_bead(self):
        band = self.light(25.0)
        left, right = band[:, 60:900], band[:, 1021:1861][:, ::-1]
        self.assertLess(np.abs(left - right).mean(), 2.0)
        self.assertGreater(left.mean(), 5.0)

    def test_nothing_is_drawn_before_the_music_builds(self):
        out, plain = self.frame(2.0)
        self.assertTrue((out <= plain).all())
        self.assertLess(out[-1].mean(), 40)  # the ground is dimmed throughout

    def test_a_gradient_runs_from_the_bead_and_turns_with_the_clock(self):
        def balance(seconds, left, right):
            band = self.light(seconds)[:, left:right]
            lit = band[(band.max(axis=2) > 80) & (band.min(axis=2) < 200)]
            return lit[:, 0].mean() / lit[:, 1].mean()

        near, far = (1020, 1180), (1680, 1860)
        # Ice blue at the bead and violet at the tip; eight bars later the other way round.
        self.assertGreater(balance(21.2, *far), 1.2 * balance(21.2, *near))
        self.assertGreater(balance(34.0, *near), 1.2 * balance(34.0, *far))
        # Half way there, one colour is passing the middle: the two never merge.
        middle = balance(27.1, 1340, 1500)
        self.assertGreater(abs(middle / balance(27.1, *near) - 1), 0.15)

    def test_the_pulse_of_each_kick_takes_the_neon_colour_of_its_bar(self):
        def front(beats):
            """Red against green where the pulse is, just after a kick."""
            band = self.light(20 + beats * BEAT + 0.07)[:, 1050:1180]
            lit = band[band.max(axis=2) > 200]
            return lit[:, 0].mean() / lit[:, 1].mean()

        turquoise, violet = front(16), front(24)  # bars four and six of the section
        self.assertLess(turquoise, 0.65)
        self.assertGreater(violet, 1.5 * turquoise)

    def test_a_kick_brightens_the_band(self):
        kick = 20 + 16 * BEAT
        self.assertGreater(self.light(kick + 0.07).sum(), 1.05 * self.light(kick - 0.05).sum())

    def test_half_size_stays_on_the_bead(self):
        motif = Motif(self.features, self.clock, NAMES, (960, 1017), (1920, 1080), (960, 540))
        out, plain = self.frame(25.0, level=0, motif=motif, size=(960, 540))
        rows, columns = np.nonzero(out.max(axis=2) > 80)
        self.assertAlmostEqual((columns.min() + columns.max()) / 2, 480, delta=3)
        self.assertAlmostEqual((rows.min() + rows.max()) / 2, 508.5, delta=5)

    def test_the_beads_ring_clears_the_painted_bead(self):
        above = self.light(25.0)[1017 - 900 - 70:1017 - 900 - 40, 960].max(axis=1)
        radius = 70 - int(np.argmax(above))
        self.assertTrue(52 <= radius <= 57, radius)

    def test_a_lower_band_leaves_room_under_a_title(self):
        low = Motif(self.features, self.clock, NAMES, (960, 1017), (1920, 1080), (1920, 1080),
                    height=0.6)

        def extent(motif):
            out, _ = self.frame(25.0, level=0, motif=motif)
            rows = np.nonzero(out[:, 1150:1800].max(axis=(1, 2)) > 150)[0]
            return rows.max() - rows.min()

        self.assertLess(extent(low), 0.75 * extent(self.motif))

    def test_the_scene_chooses_the_motifs(self):
        other = Motif(self.features, self.clock, ("eye", "eye"), (960, 1017), (1920, 1080),
                      (1920, 1080))
        out, _ = self.frame(25.0, level=0, motif=other)
        columns = np.nonzero(out[900:].max(axis=(0, 2)) > 80)[0]
        self.assertLess(columns.max(), 960 + 54 + 2 * 162 + 40)  # two cells a side
        self.assertGreater(np.abs(out[900:].astype(int) - self.light(25.0)).mean(), 5)

    def test_lettering_over_the_band_is_left_alone(self):
        titles = np.zeros((1080, 1920, 4), np.uint8)
        titles[920:1040, 700:760] = (200, 200, 200, 255)
        motif = Motif(self.features, self.clock, NAMES, (960, 1017), (1920, 1080),
                      (1920, 1080), titles)
        for seconds in (2.0, 25.0):
            out, plain = self.frame(seconds, level=200, motif=motif)
            np.testing.assert_array_equal(out[920:1040, 700:760], plain[920:1040, 700:760])
            self.assertLess(out[1079, 650, 0], 200)

    def test_a_plain_mask_keeps_the_band_off_too(self):
        mask = np.zeros((1080, 1920), np.uint8)
        mask[920:1040, 700:760] = 255
        motif = Motif(self.features, self.clock, NAMES, (960, 1017), (1920, 1080),
                      (1920, 1080), mask)
        out, plain = self.frame(25.0, level=200, motif=motif)
        np.testing.assert_array_equal(out[920:1040, 700:760], plain[920:1040, 700:760])
        self.assertLess(out[1079, 650, 0], 200)

    def test_the_band_and_its_rings_fit_the_bead_circle(self):
        wide = Motif(self.features, self.clock, NAMES, (960, 1017), (1920, 1080), (1920, 1080),
                     bead_radius=112)
        near = self.frame(25.0, level=0)[0][1007:1028, 960 + 70:960 + 112].astype(int)
        far = self.frame(25.0, level=0, motif=wide)[0][1007:1028, 960 + 70:960 + 112].astype(int)
        self.assertGreater(near.max(), 60)
        self.assertLess(far.max(), 30)
        # Along the bead's row nothing lights inside the circle's rim.
        row = self.frame(25.0, level=0, motif=wide)[0][1017, 960:].max(axis=1)
        self.assertGreaterEqual(np.nonzero(row > 60)[0].min(), 112)

    def test_no_motifs_leaves_only_the_beads_rings(self):
        bare = Motif(self.features, self.clock, (), (960, 1017), (1920, 1080), (1920, 1080))
        for seconds in (21.0, 25.0, 20 + 16 * BEAT + 0.07):
            out = self.frame(seconds, level=0, motif=bare)[0]
            rows, columns = np.nonzero(out.max(axis=2) > 40)
            self.assertGreater(len(rows), 0)
            self.assertLess(np.hypot(columns - 960, rows - 1017).max(), 46 + 14 + 10 + 12)

    def test_a_silent_track_only_dims(self):
        features = song(10, [])
        motif = Motif(features, ColourClock(features, colour_config()), NAMES, (960, 1017),
                      (1920, 1080), (1920, 1080))
        out, plain = self.frame(5.0, motif=motif)
        self.assertTrue((out <= plain).all())


if __name__ == "__main__":
    unittest.main()
