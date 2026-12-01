import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile as sf

from visualizer import render
from visualizer.engine import Engine
from visualizer.tests.synth import kick_track, write_scene
from visualizer.tests.test_effects import grey
from visualizer.tests.test_engine import LOUD, QUIET, difference, features, make_scene, solid


class FlowTests(unittest.TestCase):
    def engine(self):
        layer = grey({"flow": {"tip": [0, 90], "amount": 0.5}})
        engine = Engine(make_scene([layer]), (320, 180))
        self.addCleanup(engine.close)
        return engine

    def test_light_streams_along_the_layer_and_harder_when_loud(self):
        engine = self.engine()
        loud = difference(engine.render(0.0, LOUD), engine.render(0.4, LOUD)).mean()
        quiet = difference(engine.render(0.0, QUIET), engine.render(0.4, QUIET)).mean()
        self.assertGreater(loud, 8)
        self.assertGreater(loud, 1.5 * quiet)

    def test_each_kick_sends_a_pulse_out_from_the_tip(self):
        engine = self.engine()
        pulse = engine.render(1.0, features(1.0, kick_age=1 / 6, energy=1.0)).astype(int)
        none = engine.render(1.0, features(1.0, kick_age=100.0, energy=1.0)).astype(int)
        self.assertGreater((pulse - none)[85:95, 140:160].mean(), 25)  # 150 px out by now
        self.assertLess(np.abs(pulse - none)[85:95, 300:].mean(), 3)

    def test_a_new_kick_leaves_the_earlier_pulse_on_its_way(self):
        engine = self.engine()
        alone = features(1.0, kick_age=0.0, energy=1.0)
        followed = features(1.0, kick_age=0.0, energy=1.0, earlier_kicks=(0.25,))
        gain = engine.render(1.0, followed).astype(int) - engine.render(1.0, alone)
        self.assertGreater(gain[85:95, 215:235].mean(), 25)  # the first one, 225 px out
        self.assertLess(np.abs(gain)[85:95, :60].mean(), 3)


class PlanetTests(unittest.TestCase):
    def setUp(self):
        image = solid(320, 180, (8, 8, 16))
        y, x = np.mgrid[0:180, 0:320]
        disc = np.hypot(x - 100, y - 90) < 30
        image[disc, :3] = (150, 110, 70)
        self.disc = disc
        sky = grey({"planets": [{"at": [100, 90], "radius": 30, "period": 12}]}, image=image)
        self.engine = Engine(make_scene([sky]), (320, 180))
        self.addCleanup(self.engine.close)

    def test_the_surface_turns_and_the_sky_stands_still(self):
        a, b = self.engine.render(0.0, QUIET), self.engine.render(3.0, QUIET)
        changed = difference(a, b)
        self.assertGreater(changed[75:105, 85:115].mean(), 5)
        far = ~self.disc
        far[60:121, 70:131] = False
        self.assertEqual(changed[far].max(), 0)

    def test_comes_round_after_one_period(self):
        a, b = self.engine.render(1.0, QUIET), self.engine.render(13.0, QUIET)
        self.assertLessEqual(difference(a, b)[60:121, 70:131].max(), 2)


class OutputFolderTests(unittest.TestCase):
    def test_each_scene_writes_into_its_own_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            scene = write_scene(folder)
            audio = folder / "track.wav"
            sf.write(audio, kick_track(seconds=3.0)[0], 48000)
            with mock.patch.object(render, "_OUT", folder / "out"), \
                    contextlib.redirect_stdout(io.StringIO()):
                render.main(["still", "--audio", str(audio), "--scene", str(scene), "--at", "1"])
                render.main(["layers", "--scene", str(scene)])
            name = scene.stem
            self.assertTrue((folder / "out" / name / f"{name}_still.png").is_file())
            self.assertTrue((folder / "out" / name / "layers_check.png").is_file())


if __name__ == "__main__":
    unittest.main()
