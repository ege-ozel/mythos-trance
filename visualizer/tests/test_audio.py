import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from visualizer.audio import analyze, analyze_file
from visualizer.tests.synth import kick_track


class AnalyzeTests(unittest.TestCase):
    def test_kicks_found_at_known_times(self):
        for sr in (48000, 44100):
            samples, times = kick_track(sr=sr)
            f = analyze(samples, sr)
            self.assertEqual(len(f.kick_times), len(times))
            self.assertLess(np.max(np.abs(f.kick_times - times)), 0.02)

    def test_stereo_equals_mono(self):
        samples, _ = kick_track()
        a = analyze(samples, 48000)
        b = analyze(np.column_stack([samples, samples]), 48000)
        np.testing.assert_allclose(a.kick, b.kick)
        np.testing.assert_allclose(a.spectrum, b.spectrum, atol=1e-5)

    def test_shapes_and_ranges(self):
        f = analyze(kick_track()[0], 48000)
        self.assertEqual(f.frames, 300)
        self.assertEqual(f.spectrum.shape, (300, 48))
        for a in (f.kick, f.bass, f.energy, f.spectrum):
            self.assertTrue(np.isfinite(a).all() and a.min() >= 0 and a.max() <= 1)

    def test_kick_pulse_starts_at_hit_and_decays(self):
        samples, times = kick_track()
        f = analyze(samples, 48000)
        i = int(round(times[3] * 30))
        self.assertGreater(f.kick[i:i + 2].max(), 0.7)
        self.assertLess(f.kick[i + 8], 0.2)
        self.assertEqual(f.kick_age[0], 1000.0)

    def test_silence_is_zero_and_finite(self):
        f = analyze(np.zeros(48000 * 5), 48000)
        self.assertEqual(len(f.kick_times), 0)
        for a in (f.kick, f.bass, f.energy, f.spectrum):
            self.assertTrue(np.all(a == 0))

    def test_sustained_bass_is_not_a_kick(self):
        t = np.arange(48000 * 10) / 48000
        fade = np.clip(np.minimum(t / 2, (10 - t) / 2), 0, 1)
        f = analyze(0.5 * np.sin(2 * np.pi * 55 * t) * fade, 48000)
        self.assertEqual(len(f.kick_times), 0)

    def test_rippling_sub_bass_is_not_a_kick(self):
        # Two sustained notes beating against each other: the level ripples quickly
        # (about 1.7x from trough to peak) but nothing strikes.
        t = np.arange(48000 * 10) / 48000
        notes = 0.3 * np.sin(2 * np.pi * 42 * t) + 0.08 * np.sin(2 * np.pi * 62 * t)
        fade = np.clip(np.minimum(t / 2, (10 - t) / 2), 0, 1)
        f = analyze(notes * fade, 48000)
        steady = (f.kick_times > 2.5) & (f.kick_times < 7.5)  # the ramps do change level
        self.assertEqual(int(steady.sum()), 0)

    def test_kicks_found_over_sustained_bass(self):
        samples, times = kick_track()
        t = np.arange(len(samples)) / 48000
        f = analyze(samples + 0.2 * np.sin(2 * np.pi * 48 * t), 48000)
        self.assertEqual(len(f.kick_times), len(times))
        self.assertLess(np.max(np.abs(f.kick_times - times)), 0.03)

    def test_energy_follows_loudness(self):
        t = np.arange(48000 * 20) / 48000
        gain = np.where(t < 10, 0.05, 0.5)
        f = analyze(gain * np.sin(2 * np.pi * 200 * t), 48000)
        self.assertLess(f.energy[60:240].mean(), 0.25)
        self.assertGreater(f.energy[360:540].mean(), 0.8)

    def test_at_returns_one_frame(self):
        f = analyze(kick_track()[0], 48000)
        one = f.at(30)
        self.assertEqual(one.kick, f.kick[30])
        self.assertEqual(one.kick_age, f.kick_age[30])
        self.assertEqual(one.bass, f.bass[30])
        self.assertEqual(one.energy, f.energy[30])
        np.testing.assert_array_equal(one.spectrum, f.spectrum[30])

    def test_remembers_the_kicks_before_the_latest(self):
        samples, times = kick_track()
        f = analyze(samples, 48000)
        frame = f.at(90)  # at 3 s, six kicks have struck
        heard = 3.0 - times[times <= 3.0][::-1]
        np.testing.assert_allclose([frame.kick_age, *frame.earlier_kicks], heard, atol=0.04)
        self.assertEqual(len(f.at(270).earlier_kicks), 5)  # only the last few are kept
        self.assertEqual(f.at(0).earlier_kicks, ())

    def test_file_matches_array(self):
        samples, _ = kick_track(seconds=3.0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kick.wav"
            sf.write(path, samples, 48000, subtype="DOUBLE")
            f = analyze_file(path)
        np.testing.assert_allclose(f.kick, analyze(samples, 48000).kick)


if __name__ == "__main__":
    unittest.main()
