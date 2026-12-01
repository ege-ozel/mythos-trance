import contextlib
import io
import json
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
from visualizer.tests.synth import colour_config, kick_track, song, write_scene


def probe(path):
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(path)],
        capture_output=True, encoding="utf-8", errors="replace")
    return result.stderr


class Recorder:
    """Stands in for the engine and notes what it was asked to draw."""

    scene = None

    def __init__(self):
        self.calls = []
        self.features = []

    def render(self, time, features, outro=0.0, **events):
        self.features.append(features)
        self.calls.append((time, outro, events))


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
        # A quiet half minute, so it holds a blink (from 6 s) and an eagle pass (from 8 s).
        features = analyze(np.zeros(48000 * 30), 48000)
        with Engine(load_scene(self.scene), (320, 180)) as engine:
            for start in (182, 300):  # inside the first blink, inside the pass
                part = list(iter_frames(engine, features, start=start, count=3))
                whole = list(iter_frames(engine, features, start=0, count=start + 3))
                for a, b in zip(part, whole[start:]):
                    np.testing.assert_array_equal(a, b)

    def test_colours_and_motif_are_laid_on_alike_in_preview_and_full(self):
        features = song(30, [(10, 48)])
        with Engine(load_scene(self.scene), (320, 180)) as engine:
            (plain,) = iter_frames(engine, features, start=450, count=1)
        config = json.loads(self.scene.read_text(encoding="utf-8"))
        config.update(colours=colour_config(), motif=["ram_horn", "eye"])
        self.scene.write_text(json.dumps(config), encoding="utf-8")
        with Engine(load_scene(self.scene), (320, 180)) as engine:
            (part,) = iter_frames(engine, features, start=450, count=1)
            whole = list(iter_frames(engine, features, start=0, count=451))
        np.testing.assert_array_equal(part, whole[450])
        self.assertFalse(np.array_equal(part[160:], plain[160:]))

    def test_the_surge_of_each_eight_bars_reaches_the_engine(self):
        features = song(30, [(5, 48)])
        recorder = Recorder()
        list(iter_frames(recorder, features, start=0, count=features.frames))
        surge = [kwargs_features.surge for kwargs_features in recorder.features]
        self.assertEqual(surge[round(18 * 30)], 0.0)
        self.assertGreater(surge[-1], 0.5)

    def test_looks_follow_the_song_into_the_engine(self):
        config = json.loads(self.scene.read_text(encoding="utf-8"))
        glow = next(item for item in config["layers"] if item["name"] == "glow")
        del glow["closed"], glow["effects"]
        glow["looks"] = {"every_bars": 8, "glide_bars": 2, "dip": 0.4, "rest": 0.65,
                         "variants": [{"gamma": 1.0, "strength": 1.0, "fade": 0.0}] * 2}
        self.scene.write_text(json.dumps(config), encoding="utf-8")
        recorder = Recorder()
        with contextlib.redirect_stdout(io.StringIO()):
            recorder.scene = load_scene(self.scene)
        features = song(40, [(5, 64)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        looks = [events["looks"]["glow"] for _, _, events in recorder.calls]
        self.assertEqual(looks[0], (0, 0, 0.0, 0.65))
        self.assertEqual(looks[round(24 * 30)][:2], (1, 1))

    def test_events_reach_the_engine(self):
        features = analyze(np.zeros(48000 * 30), 48000)
        recorder = Recorder()
        list(iter_frames(recorder, features, start=0, count=features.frames))
        blinks = [kwargs["blink"] for _, _, kwargs in recorder.calls]
        passes = [kwargs["flight"] for _, _, kwargs in recorder.calls]
        self.assertAlmostEqual(max(blinks), 1.0)
        self.assertIsNone(passes[0])
        self.assertIsNotNone(passes[300])

    def test_outro_ramps_over_last_eight_seconds(self):
        features = analyze(np.zeros(48000 * 20), 48000)
        recorder = Recorder()
        for start in (0, 360, 480, 599):
            list(iter_frames(recorder, features, start=start, count=1))
        times, outros, _ = zip(*recorder.calls)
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

    def test_still_writes_a_png(self):
        code, _ = self.run_main("still", "--at", "2", out="kare.png")
        self.assertEqual(code, 0)
        self.assertEqual(np.asarray(Image.open(self.out)).shape, (1080, 1920, 3))

    def test_layers_check_lists_missing_files(self):
        (self.folder / "ground.png").unlink()
        (self.folder / "bird.png").unlink()
        self.out = self.folder / "katmanlar.png"
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["layers", "--scene", str(self.scene), "--out", str(self.out)])
        self.assertEqual(code, 0)
        self.assertIn("eksik: ground.png", output.getvalue())
        self.assertIn("eksik: bird.png", output.getvalue())
        sheet = np.asarray(Image.open(self.out)).astype(int)
        magenta = np.abs(sheet - (255, 0, 255)).max(axis=2) < 3
        self.assertGreater(magenta.mean(), 0.02)

    def test_layers_check_reports_a_wrong_background(self):
        Image.new("RGB", (40, 60), (255, 255, 255)).save(self.folder / "figure.png")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["layers", "--scene", str(self.scene),
                         "--out", str(self.folder / "k.png")])
        self.assertEqual(code, 0)
        self.assertIn("figure.png: no green background", output.getvalue())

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
