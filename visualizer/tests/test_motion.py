import unittest

import numpy as np

from visualizer.audio import SPECTRUM_BANDS, AudioFeatures, FrameFeatures, analyze, gate
from visualizer.colours import Section
from visualizer.motion import Pose, blink_closure, flight_at, flights, pose, surges
from visualizer.tests.synth import BEAT, kick_track


def frame(kick=0.0, bass=0.0, energy=0.0, drive=0.0, surge=0.0):
    return FrameFeatures(kick, 1000.0, bass, energy, np.zeros(SPECTRUM_BANDS, np.float32), drive,
                         surge)


def track(seconds, energy):
    n = int(seconds * 30)
    level = np.full(n, float(energy))
    zero = np.zeros(n)
    return AudioFeatures(30, zero, zero + 1000, zero, level, np.zeros((n, SPECTRUM_BANDS)),
                         np.zeros(0), zero)


class PoseTests(unittest.TestCase):
    def test_rest_pose(self):
        self.assertEqual(pose([], 3.0, frame()), Pose())

    def test_drift_breathe_sway(self):
        drift = pose([{"kind": "drift", "x": 10, "y": 4, "period": 40}], 10.0, frame())
        self.assertAlmostEqual(drift.dx, 10)
        self.assertAlmostEqual(drift.dy, 4)
        breathe = pose([{"kind": "breathe", "amount": 0.02, "period": 8, "phase": 0.25}], 0.0, frame())
        self.assertAlmostEqual(breathe.scale, 1.02)
        sway = pose([{"kind": "sway", "degrees": 3, "period": 12}], 9.0, frame())
        self.assertAlmostEqual(sway.angle, -3)

    def test_spin_and_boost(self):
        spin = [{"kind": "spin", "turn": 40, "boost": 1.5}]
        self.assertAlmostEqual(pose(spin, 10.0, frame()).angle, 90)
        self.assertAlmostEqual(pose(spin, 10.0, frame(drive=4)).angle, 360 * 16 / 40)
        reverse = pose([{"kind": "spin", "turn": -40}], 10.0, frame())
        self.assertAlmostEqual(reverse.angle, -90)

    def test_a_surge_multiplies_the_speed_of_turning(self):
        spin = [{"kind": "spin", "turn": 40, "boost": 1.5, "surge": 4}]
        # One surge second adds three more seconds of turning at the loud speed of 2.5.
        self.assertAlmostEqual(pose(spin, 10.0, frame(drive=4, surge=1)).angle,
                               360 * (16 + 7.5) / 40)
        reverse = [{"kind": "spin", "turn": -40, "surge": 4}]
        self.assertAlmostEqual(pose(reverse, 10.0, frame(surge=1)).angle, -360 * 13 / 40)  # no boost: three seconds more
        flip = [{"kind": "flip", "period": 8, "surge": 4}]
        self.assertAlmostEqual(pose(flip, 1.0, frame(surge=1)).squeeze, -1)
        plain = [{"kind": "spin", "turn": 40}]
        self.assertAlmostEqual(pose(plain, 10.0, frame(surge=5)).angle, 90)

    def test_flip_never_vanishes(self):
        flip = [{"kind": "flip", "period": 8}]
        self.assertAlmostEqual(pose(flip, 4.0, frame()).squeeze, -1)
        self.assertAlmostEqual(abs(pose(flip, 2.0, frame()).squeeze), 0.04)
        # Edge-on it fades out instead of showing as a stray vertical line.
        self.assertAlmostEqual(pose(flip, 2.0, frame()).brightness, 0.0)
        self.assertAlmostEqual(pose(flip, 4.0, frame()).brightness, 1.0)

    def test_music_motions_are_gated(self):
        motions = [{"kind": "bass_lift", "px": 6}, {"kind": "kick_flare", "amount": 0.5},
                   {"kind": "energy_glow", "amount": 0.1}]
        loud = pose(motions, 1.0, frame(kick=1, bass=1, energy=1))
        self.assertAlmostEqual(loud.dy, -6)
        self.assertAlmostEqual(loud.brightness, 1.5 * 1.1)
        self.assertEqual(pose(motions, 1.0, frame(kick=1, bass=1, energy=0.1)), Pose())

    def test_motions_combine(self):
        both = pose([{"kind": "drift", "x": 10, "period": 4}] * 2
                    + [{"kind": "breathe", "amount": 0.1, "period": 4}] * 2, 1.0, frame())
        self.assertAlmostEqual(both.dx, 20)
        self.assertAlmostEqual(both.scale, 1.21)

    def test_unknown_kind_is_named(self):
        with self.assertRaisesRegex(ValueError, "wobble"):
            pose([{"kind": "wobble"}], 0.0, frame())


class SurgeTests(unittest.TestCase):
    def test_one_short_surge_at_the_end_of_every_eight_bars(self):
        section = Section(10.0, 10.0 + 127 * BEAT, BEAT)  # 32 bars
        surge = surges([section], 80 * 30, 30)
        speed = np.diff(surge) * 30
        marks = [10.0 + n * 32 * BEAT for n in (1, 2, 3, 4)]
        for mark in marks:
            self.assertGreater(speed[round(mark * 30) - 1], 0.95, mark)
            self.assertAlmostEqual(speed[round((mark - 3 * BEAT) * 30)], 0.0)
            self.assertAlmostEqual(speed[round((mark + 5 * BEAT) * 30)], 0.0)
        quiet = np.ones(len(speed), bool)
        for mark in marks:
            quiet[round((mark - 2 * BEAT) * 30) - 1:round((mark + 4 * BEAT) * 30) + 1] = False
        self.assertAlmostEqual(np.abs(speed[quiet]).max(), 0.0)
        # Two beats up and a bar down: three beats' worth of surge each.
        self.assertAlmostEqual(surge[-1], 4 * 3 * BEAT, delta=0.1)

    def test_no_sections_no_surge(self):
        np.testing.assert_array_equal(surges([], 90, 30), np.zeros(90))


class EventTests(unittest.TestCase):
    def test_blinks_only_in_calm(self):
        self.assertTrue(np.all(blink_closure(track(60, 0.9)) == 0))
        calm = blink_closure(track(60, 0.1))
        self.assertEqual(len(calm), 1800)
        starts = np.nonzero((calm[1:] > 0) & (calm[:-1] == 0))[0] / 30
        self.assertGreaterEqual(len(starts), 2)
        self.assertGreaterEqual(np.diff(starts).min(), 12.0)
        self.assertAlmostEqual(calm.max(), 1.0)

    def test_flights_spaced_and_inside_track(self):
        passes = flights(track(200, 0.1))
        self.assertGreaterEqual(len(passes), 3)
        for start, end in passes:
            self.assertAlmostEqual(end - start, 14.0)
            self.assertLessEqual(end, 200)
        self.assertGreaterEqual(np.diff([s for s, _ in passes]).min(), 45.0)
        self.assertEqual(flights(track(200, 0.9)), [])

    def test_flights_stay_in_breaks(self):
        loud = track(200, 0.9)
        loud.energy[20 * 30:22 * 30] = 0.1  # a short dip is not a break
        loud.energy[100 * 30:120 * 30] = 0.1
        passes = flights(loud)
        self.assertEqual(len(passes), 1)
        self.assertGreaterEqual(passes[0][0], 100.0)
        self.assertLessEqual(passes[0][1], 128.0)

    def test_flight_at(self):
        passes = [(10.0, 24.0)]
        self.assertIsNone(flight_at(passes, 9.9))
        self.assertIsNone(flight_at(passes, 24.1))
        self.assertAlmostEqual(flight_at(passes, 17.0).progress, 0.5)
        self.assertEqual(flight_at(passes, 17.0).wings, 1.0)  # gliding, wings level

    def test_wings_beat_between_up_and_level(self):
        passes = [(10.0, 24.0)]
        self.assertEqual(flight_at(passes, 10.0).wings, 0.0)  # raised
        self.assertAlmostEqual(flight_at(passes, 10.0 + 0.3).wings, 0.5)
        self.assertAlmostEqual(flight_at(passes, 10.0 + 0.6).wings, 1.0)  # level
        self.assertAlmostEqual(flight_at(passes, 10.0 + 1.2).wings, 0.0)

    def test_the_wings_move_gently(self):
        passes = [(10.0, 24.0)]
        seen = [flight_at(passes, 10.0 + i / 30).wings for i in range(int(14 * 30))]
        self.assertLess(np.abs(np.diff(seen)).max(), 0.12)
        self.assertTrue(0 <= min(seen) and max(seen) <= 1)
        # They settle level for the glide in the middle of the pass and leave it again.
        self.assertTrue(all(wing == 1.0 for wing in seen[int(5.5 * 30):int(8.5 * 30)]))

    def test_same_input_same_events(self):
        a, b = track(120, 0.1), track(120, 0.1)
        np.testing.assert_array_equal(blink_closure(a), blink_closure(b))
        self.assertEqual(flights(a), flights(b))


class DriveTests(unittest.TestCase):
    def test_gate(self):
        self.assertEqual(gate(0.2), 0)
        self.assertEqual(gate(0.9), 1)
        self.assertAlmostEqual(float(gate(0.525)), 0.5)

    def test_drive_accumulates(self):
        silent = analyze(np.zeros(48000 * 3), 48000)
        self.assertTrue(np.all(silent.drive == 0))
        loud = analyze(kick_track()[0], 48000)
        self.assertTrue(np.all(np.diff(loud.drive) >= 0))
        np.testing.assert_allclose(loud.drive, np.cumsum(gate(loud.energy)) / 30)
        self.assertEqual(loud.at(40).drive, loud.drive[40])


if __name__ == "__main__":
    unittest.main()
