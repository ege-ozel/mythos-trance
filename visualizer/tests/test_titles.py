import contextlib
import io
import json
import tempfile
import unittest
from dataclasses import replace

import numpy as np

from visualizer.engine import Engine
from visualizer.scene import load_scene
from visualizer.tests.synth import write_scene
from visualizer.tests.test_engine import QUIET, backdrop, make_scene, solid


def lettering():
    """One white block of a letter on a 320x180 canvas."""
    titles = np.zeros((180, 320, 4), np.uint8)
    titles[70:110, 140:180] = 255
    return titles


class TitleShadowTests(unittest.TestCase):
    def render(self, shadow):
        scene = make_scene([backdrop(solid(320, 180, (200, 160, 90)))], titles=lettering())
        engine = Engine(replace(scene, title_shadow=shadow), (320, 180))
        self.addCleanup(engine.close)
        return engine.render(1.0, QUIET).astype(int)

    def test_darkens_the_painting_around_the_letters(self):
        plain, shaded = self.render(0.0), self.render(0.7)
        beside, far = (slice(80, 100), slice(130, 135)), (slice(80, 100), slice(20, 60))
        self.assertLess(shaded[beside].mean(), 0.7 * plain[beside].mean())
        np.testing.assert_allclose(shaded[far], plain[far], atol=1)
        # The letters themselves stay as painted.
        np.testing.assert_allclose(shaded[75:105, 145:175], plain[75:105, 145:175], atol=1)

    def test_a_scene_says_how_dark(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_scene(folder)

            def load():
                with contextlib.redirect_stdout(io.StringIO()):
                    return load_scene(path)

            self.assertEqual(load().title_shadow, 0.0)
            config = json.loads(path.read_text(encoding="utf-8"))
            config["titles"]["shadow"] = 0.6
            path.write_text(json.dumps(config), encoding="utf-8")
            self.assertEqual(load().title_shadow, 0.6)


if __name__ == "__main__":
    unittest.main()
