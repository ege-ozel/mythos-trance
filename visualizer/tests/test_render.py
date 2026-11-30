import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image

from visualizer.audio import analyze
from visualizer.engine import Engine
from visualizer.render import encode, iter_frames, main
from visualizer.scene import load_scene
from visualizer.tests.synth import kick_track, write_scene


def probe(path):
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(path)],
        capture_output=True, encoding="utf-8", errors="replace")
    return result.stderr


def black_frames(count, size=(64, 36)):
    for _ in range(count):
        yield np.zeros((size[1], size[0], 3), np.uint8)


class RenderTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "Kuyaş deneme klasörü"
        self.folder.mkdir()
        self.scene = write_scene(self.folder)
        self.audio = self.folder / "Ülgen parçası.wav"
        sf.write(self.audio, kick_track(seconds=6.0)[0], 48000)

    def run_main(self, mode, *extra, out="çıktı.mp4"):
        self.out = self.folder / out
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main([mode, "--audio", str(self.audio), "--scene", str(self.scene),
                         "--out", str(self.out), *extra])
        return code, output.getvalue()

    def test_preview_with_turkish_paths(self):
        code, _ = self.run_main("preview", "--start", "2", "--seconds", "1")
        self.assertEqual(code, 0)
        info = probe(self.out)
        # One "bt709" in the brackets means matrix, primaries and transfer all agree.
        for expected in ("1920x1080", "30 fps", "yuv420p(tv, bt709, progressive)", "Audio: aac",
                         "Duration: 00:00:01.0"):
            self.assertIn(expected, info)

    def test_preview_frames_match_full(self):
        features = analyze(kick_track(seconds=6.0)[0], 48000)
        with Engine(load_scene(self.scene)) as engine:
            part = list(iter_frames(engine, features, start=60, count=3))
            whole = list(iter_frames(engine, features, start=0, count=63))
        self.assertEqual(len(part), 3)
        for a, b in zip(part, whole[60:63]):
            np.testing.assert_array_equal(a, b)

    def test_outro_ramps_over_last_eight_seconds(self):
        class Recorder:
            def __init__(self):
                self.calls = []

            def render(self, time, features, outro=0.0):
                self.calls.append((time, outro))

        features = analyze(np.zeros(48000 * 20), 48000)
        recorder = Recorder()
        for start in (0, 360, 480, 599):
            list(iter_frames(recorder, features, start=start, count=1))
        times, outros = zip(*recorder.calls)
        np.testing.assert_allclose(times, [0.0, 12.0, 16.0, 599 / 30])
        np.testing.assert_allclose(outros, [0.0, 0.0, 0.5, (599 / 30 - 12) / 8])

    def test_preview_clipped_at_end(self):
        code, _ = self.run_main("preview", "--start", "5.5", "--seconds", "20")
        self.assertEqual(code, 0)
        self.assertIn("Duration: 00:00:00.5", probe(self.out))

    def test_start_past_end(self):
        code, output = self.run_main("preview", "--start", "6", "--seconds", "20")
        self.assertEqual(code, 2)
        self.assertTrue(output.strip())
        self.assertFalse(self.out.exists())

    def test_full_covers_the_track(self):
        code, output = self.run_main("full")
        self.assertEqual(code, 0)
        self.assertIn("Duration: 00:00:06.0", probe(self.out))
        self.assertIn("180/180", output)

    def test_still_and_debug_masks(self):
        code, _ = self.run_main("still", "--at", "2", out="kare.png")
        self.assertEqual(code, 0)
        plain = np.asarray(Image.open(self.out))
        self.assertEqual(plain.shape, (1080, 1920, 3))
        code, _ = self.run_main("still", "--at", "2", "--debug-masks", out="maske.png")
        self.assertEqual(code, 0)
        tinted = np.asarray(Image.open(self.out))
        changed = np.abs(tinted.astype(int) - plain.astype(int)).max(axis=2) > 20
        self.assertGreater(changed.mean(), 0.3)

    def test_still_past_end(self):
        code, _ = self.run_main("still", "--at", "60", out="kare.png")
        self.assertEqual(code, 2)
        self.assertFalse(self.out.exists())

    def test_report_lists_ten_second_windows(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["report", "--audio", str(self.audio)])
        self.assertEqual(code, 0)
        self.assertRegex(output.getvalue(), r"0:00\s+kick=\s*12\s+bass=\d\.\d\d\s+energy=\d\.\d\d")

    @unittest.skipUnless(sys.platform == "win32", "only Windows refuses to replace an open file")
    def test_open_destination_keeps_the_new_video(self):
        self.run_main("preview", "--start", "0", "--seconds", "1")
        with open(self.out, "rb"):  # a player showing the previous preview
            code, output = self.run_main("preview", "--start", "0", "--seconds", "2")
        self.assertEqual(code, 0)
        saved = self.out.with_name("çıktı_2.mp4")
        self.assertIn(f"Hazır: {saved}", output)
        self.assertIn("Duration: 00:00:02.0", probe(saved))
        self.assertIn("Duration: 00:00:01.0", probe(self.out))
        self.assertEqual(list(self.folder.glob("*.partial.mp4")), [])

    def test_failed_encode_leaves_nothing(self):
        out = self.folder / "bozuk.mp4"
        partial = self.folder / "bozuk.partial.mp4"
        with self.assertRaises(RuntimeError):
            encode(black_frames(30), out, self.folder / "yok.wav", 0.0, 1.0, size=(64, 36))
        self.assertFalse(out.exists() or partial.exists())

        def interrupted():
            yield from black_frames(10)
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            encode(interrupted(), out, self.audio, 0.0, 1.0, size=(64, 36))
        self.assertFalse(out.exists() or partial.exists())


if __name__ == "__main__":
    unittest.main()
