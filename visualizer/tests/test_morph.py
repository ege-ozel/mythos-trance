import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from visualizer.colours import Section
from visualizer.engine import Engine
from visualizer.looks import EyeClock, MorphClock
from visualizer.render import iter_frames
from visualizer.scene import Layer, load_scene
from visualizer.tests.synth import SCREEN, song, write_scene
from visualizer.tests.test_engine import QUIET, backdrop, make_scene, solid
from visualizer.tests.test_render import Recorder

MORPH = {"every_bars": 8, "hold_bars": 4, "glide_bars": 1}
# A bar is 2 s: it changes around every 16 s, takes 2 s and stays 8 s.
SECTIONS = [Section(10.0, 80.0, 0.5)]
EYES = {"rest": 0.0, "flare": 1.8}


class MorphClockTests(unittest.TestCase):
    def share(self, time, sections=SECTIONS):
        first, second, share, opacity = MorphClock(sections, MORPH).at(time)
        self.assertEqual((first, second, opacity), (0, 1, 1.0))
        return share

    def test_turns_around_each_eight_bar_mark_stays_and_comes_back(self):
        for time, expected in ((0, 0), (18, 0), (25, 0), (26, 0.5), (27, 1), (30, 1),
                               (33, 1), (34, 0.5), (35, 0), (41, 0), (42, 0.5)):
            self.assertAlmostEqual(self.share(time), expected, 6, time)

    def test_is_back_when_the_section_ends(self):
        self.assertAlmostEqual(self.share(78), 1.0)
        self.assertAlmostEqual(self.share(80), 0.5)
        self.assertAlmostEqual(self.share(82), 0.0)

    def test_without_sections_stays_as_painted(self):
        self.assertEqual(self.share(30, []), 0.0)

    def test_never_jumps(self):
        shares = np.array([self.share(t) for t in np.arange(0, 100, 1 / 30)])
        self.assertLess(np.abs(np.diff(shares)).max(), 0.06)


class EyeClockTests(unittest.TestCase):
    def test_out_in_a_break_lit_in_a_section_flaring_with_the_change(self):
        clock = EyeClock(SECTIONS, EYES, MorphClock(SECTIONS, MORPH))
        for time, level in ((0, 0.0), (18, 1.0), (30, 1.8), (38, 1.0), (100, 0.0)):
            self.assertAlmostEqual(clock.at(time), level, 6, time)

    def test_without_a_morph_it_never_flares(self):
        self.assertAlmostEqual(EyeClock(SECTIONS, EYES).at(30.0), 1.0)

    def test_without_sections_the_eyes_rest(self):
        self.assertEqual(EyeClock([], {"rest": 0.2, "flare": 1.8}).at(30.0), 0.2)


    def test_a_breathing_glow_never_lets_the_eyes_go_dull(self):
        # No sections: the glow sits at 0.6 of itself, breathing down by 0.5 of that.
        clock = EyeClock([], {"rest": 1.0, "flare": 1.8, "glow": 0.5,
                              "breath": {"period": 4.0, "depth": 0.5}})
        for time, level in ((0.0, 1.3), (2.0, 1.15), (4.0, 1.3), (1.0, 1.225)):
            self.assertAlmostEqual(clock.at(time), level, 6, time)

    def test_the_glow_is_fullest_in_a_section(self):
        clock = EyeClock(SECTIONS, {"rest": 1.0, "flare": 1.8, "glow": 0.5})
        self.assertAlmostEqual(clock.at(18.0), 1.5, 6)

class EyeEngineTests(unittest.TestCase):
    def test_the_eyes_go_out_and_flare_and_nothing_else_changes(self):
        face = solid(120, 60, (120, 100, 80))
        layer = Layer("face", "image", [face], target=(100, 60),
                      effects={"eyes": {"at": [[30, 30], [90, 30]], "radius": [8, 5],
                                        **EYES}})
        engine = Engine(make_scene([backdrop(solid(320, 180, (0, 0, 0))), layer]), (320, 180))
        self.addCleanup(engine.close)

        def seen(**events):
            return engine.render(2.0, QUIET, **events).astype(int)

        painted, out, flare = (seen(eyes={"face": level}) for level in (1.0, 0.0, 1.8))
        np.testing.assert_array_equal(seen(), painted)
        for eye in ((90, 130), (90, 190)):  # row, column
            self.assertLess(out[eye][0], painted[eye][0] - 40)
            self.assertGreater(flare[eye][0], painted[eye][0] + 60)
        np.testing.assert_allclose(out[65, 160], painted[65, 160], atol=1)
        np.testing.assert_allclose(flare[65, 160], painted[65, 160], atol=1)


class MorphSceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = write_scene(self.folder)
        for name, colour in (("plain.png", (150, 90, 40)), ("lit.png", (250, 200, 90))):
            image = Image.new("RGB", (320, 180), SCREEN)
            ImageDraw.Draw(image).rectangle((100, 40, 219, 139), fill=colour)
            image.save(self.folder / name)

    def load(self, **changes):
        morph = {"file": "lit.png", **MORPH}
        morph.update(changes)
        config = json.loads(self.path.read_text(encoding="utf-8"))
        config["layers"].append({
            "name": "seat", "file": "plain.png", "key": "green", "scale": 1.0,
            "origin": [160, 90], "target": [160, 90],
            "effects": {"eyes": {"at": [[140, 60], [180, 60]], "radius": [6, 4], **EYES}},
            "morph": {k: v for k, v in morph.items() if v is not None}})
        self.path.write_text(json.dumps(config), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return load_scene(self.path)

    def test_a_morphing_layer_holds_both_paintings(self):
        layer = self.load().layers[-1]
        self.assertEqual(len(layer.images), 2)
        self.assertGreater(layer.images[1][90, 160, 0], layer.images[0][90, 160, 0])
        self.assertEqual(layer.looks, MORPH)

    def test_morph_needs_all_its_settings(self):
        with self.assertRaisesRegex(ValueError, "morph.hold_bars"):
            self.load(hold_bars=None)

    def test_morph_and_eyes_reach_the_engine(self):
        recorder = Recorder()
        recorder.scene = self.load()
        features = song(40, [(5, 64)])
        list(iter_frames(recorder, features, start=0, count=features.frames))
        events = [events for _, _, events in recorder.calls]
        mark = round((5 + 32 * 60 / 137 + 3) * 30)  # a little after the first eight bars
        self.assertEqual(events[0]["looks"]["seat"], (0, 1, 0.0, 1.0))
        self.assertAlmostEqual(events[mark]["looks"]["seat"][2], 1.0)
        self.assertAlmostEqual(events[0]["eyes"]["seat"], 0.0)
        self.assertAlmostEqual(events[mark]["eyes"]["seat"], 1.8, 3)


if __name__ == "__main__":
    unittest.main()
