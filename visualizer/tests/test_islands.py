import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from visualizer.assets import split_islands
from visualizer.motion import pose
from visualizer.scene import load_scene
from visualizer.tests.synth import SCREEN, write_scene
from visualizer.tests.test_motion import frame


def painted(*boxes, size=(200, 100)):
    rgba = np.zeros((size[1], size[0], 4), np.uint8)
    for left, top, right, bottom in boxes:
        rgba[top:bottom, left:right] = (200, 120, 40, 255)
    return rgba


def put_back(islands, shape):
    out = np.zeros(shape, int)
    for sprite, (x, y) in islands:
        height, width = sprite.shape[:2]
        out[y:y + height, x:x + width] += sprite
    return out


class SplitIslandTests(unittest.TestCase):
    def test_each_shape_becomes_its_own_sprite_from_left_to_right(self):
        art = painted((120, 20, 160, 60), (10, 30, 50, 80))
        islands = split_islands(art, solid=64, smallest=100)
        self.assertEqual(len(islands), 2)
        self.assertLess(islands[0][1][0], islands[1][1][0])
        np.testing.assert_array_equal(put_back(islands, art.shape), art)

    def test_faint_edges_and_specks_go_with_the_nearest_island(self):
        art = painted((10, 30, 50, 80), (120, 20, 160, 60))
        art[30:80, 50:53] = (20, 12, 4, 30)  # a soft edge
        art[10:13, 170:173] = (200, 120, 40, 255)  # a speck
        islands = split_islands(art, solid=64, smallest=100)
        self.assertEqual(len(islands), 2)
        np.testing.assert_array_equal(put_back(islands, art.shape), art)
        self.assertGreater(islands[0][0].shape[1], 42)

    def test_shapes_that_touch_stay_together(self):
        art = painted((10, 30, 50, 80), (120, 30, 160, 80), (50, 50, 120, 54))
        self.assertEqual(len(split_islands(art, solid=64, smallest=100)), 1)

    def test_no_shape_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "island"):
            split_islands(painted(), solid=64, smallest=100)


class SwivelTests(unittest.TestCase):
    def test_a_swivel_narrows_and_widens_but_never_flips(self):
        motion = [{"kind": "swivel", "amount": 0.1, "period": 8.0}]
        self.assertAlmostEqual(pose(motion, 0.0, frame()).squeeze, 1.0)
        self.assertAlmostEqual(pose(motion, 4.0, frame()).squeeze, 0.9)
        self.assertAlmostEqual(pose(motion, 8.0, frame()).squeeze, 1.0)


class IslandSceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = write_scene(self.folder)
        image = Image.new("RGB", (320, 180), SCREEN)
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 40, 79, 99), fill=(150, 90, 40))
        draw.rectangle((220, 60, 259, 119), fill=(150, 90, 40))
        image.save(self.folder / "islands.png")

    def load(self, **changes):
        islands = {"solid": 64, "smallest": 100,
                   "rock": {"degrees": 4, "period": 13},
                   "bob": {"y": 6, "period": 9},
                   "swivel": {"amount": 0.07, "period": 17}}
        effects = changes.pop("effects", {})
        islands.update(changes)
        config = json.loads(self.path.read_text(encoding="utf-8"))
        config["layers"].insert(1, {
            "name": "isles", "file": "islands.png", "key": "green", "scale": 0.5,
            "effects": effects,
            "origin": [160, 90], "target": [100, 50],
            "motions": [{"kind": "drift", "x": 3, "period": 20}],
            "islands": {k: v for k, v in islands.items() if v is not None}})
        self.path.write_text(json.dumps(config), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            scene = load_scene(self.path)
        return [layer for layer in scene.layers if layer.name.startswith("isles")]

    def test_each_island_stays_where_it_was_painted(self):
        layers = self.load()
        self.assertEqual([layer.name for layer in layers], ["isles-1", "isles-2"])
        for layer, painted_centre in zip(layers, ((50, 70), (240, 90))):
            self.assertEqual(layer.origin, layer.pivot)
            expected = (100 + 0.5 * (painted_centre[0] - 160),
                        50 + 0.5 * (painted_centre[1] - 90))
            np.testing.assert_allclose(layer.target, expected, atol=0.5)
            self.assertEqual(layer.scale, 0.5)

    def test_each_island_moves_in_its_own_time(self):
        first, second = self.load()
        for layer in (first, second):
            self.assertEqual([m["kind"] for m in layer.motions],
                             ["drift", "sway", "drift", "swivel"])
        self.assertNotEqual(first.motions[1]["period"], second.motions[1]["period"])
        self.assertNotEqual(first.motions[2]["phase"], second.motions[2]["phase"])
        # Neighbours lean opposite ways.
        self.assertLess(first.motions[1]["degrees"] * second.motions[1]["degrees"], 0)

    def test_every_island_gets_the_layer_effects(self):
        shimmer = {"shimmer": {"below_y": 0, "amount": 0.9, "pale": True}}
        for layer in self.load(effects=shimmer):
            self.assertEqual(layer.effects, shimmer)

    def test_islands_need_all_their_settings(self):
        with self.assertRaisesRegex(ValueError, "islands.rock"):
            self.load(rock=None)


if __name__ == "__main__":
    unittest.main()
