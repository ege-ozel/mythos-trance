import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.scene import load_scene
from visualizer.tests.synth import write_scene

TENGRI = Path(__file__).resolve().parents[1] / "scenes" / "tengri.json"


class SceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = write_scene(self.folder)

    def edit(self, change):
        config = json.loads(self.path.read_text(encoding="utf-8"))
        change(config)
        self.path.write_text(json.dumps(config), encoding="utf-8")

    def load(self, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            scene = load_scene(self.path, **kwargs)
        return scene, output.getvalue()

    def layer(self, scene, name):
        return next(item for item in scene.layers if item.name == name)

    def test_layers_back_to_front(self):
        scene, _ = self.load()
        self.assertEqual([item.name for item in scene.layers],
                         ["sky", "symbols-1", "glow", "haze", "bird", "ground", "figure"])
        self.assertEqual(scene.canvas, (320, 180))
        self.assertEqual(scene.titles.shape, (180, 320, 4))

    def test_layer_contents(self):
        scene, _ = self.load()
        symbol = self.layer(scene, "symbols-1")
        self.assertEqual((symbol.blend, symbol.target, symbol.origin), ("add", (60, 60), (20, 20)))
        self.assertEqual(len(self.layer(scene, "glow").images), 2)
        self.assertEqual(len(self.layer(scene, "bird").images), 4)
        self.assertEqual(self.layer(scene, "haze").images, [])
        self.assertEqual(self.layer(scene, "haze").effects["band"], [110, 130])
        self.assertEqual(self.layer(scene, "figure").follow, "ground")
        self.assertEqual(self.layer(scene, "sky").pivot, (160, 90))
        self.assertEqual(scene.anchors["staff"], ("figure", (20, 5)))

    def test_symbol_group_scale_and_strength(self):
        self.edit(lambda c: c["layers"][1].update(scale=1.5, opacity=1.7))
        scene, _ = self.load()
        symbol = self.layer(scene, "symbols-1")
        self.assertEqual((symbol.scale, symbol.opacity), (1.5, 1.7))

    def test_optional_layers_are_skipped(self):
        (self.folder / "bird.png").unlink()
        (self.folder / "closed.png").unlink()
        scene, output = self.load()
        self.assertNotIn("bird", [item.name for item in scene.layers])
        self.assertEqual(len(self.layer(scene, "glow").images), 1)
        self.assertIn("bird.png", output)
        self.assertIn("closed.png", output)

    def test_required_layer_missing_names_file(self):
        (self.folder / "ground.png").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "ground.png"):
            self.load()

    def test_other_layer_directory(self):
        with self.assertRaisesRegex(FileNotFoundError, "sky.png"):
            self.load(layers_dir=self.folder / "nowhere")

    def test_missing_key_names_layer_and_key(self):
        self.edit(lambda c: c["layers"][5].pop("scale"))
        with self.assertRaisesRegex(ValueError, "layer 'ground' missing key 'scale'"):
            self.load()

    def test_missing_scene_key(self):
        self.edit(lambda c: c.pop("accents"))
        with self.assertRaisesRegex(ValueError, "missing key 'accents'"):
            self.load()

    def test_missing_accent_is_named(self):
        self.edit(lambda c: c["accents"].pop("ring_speed"))
        with self.assertRaisesRegex(ValueError, "accents.ring_speed"):
            self.load()

    def test_unknown_follow(self):
        self.edit(lambda c: c["layers"][6].update(follow="nobody"))
        with self.assertRaisesRegex(ValueError, "nobody"):
            self.load()

    def test_unknown_anchor_layer(self):
        self.edit(lambda c: c["anchors"]["eye"].update(layer="nothing"))
        with self.assertRaisesRegex(ValueError, "nothing"):
            self.load()

    def test_cover_size_must_match_canvas(self):
        Image.new("RGB", (100, 100)).save(self.folder / "cover.png")
        with self.assertRaisesRegex(ValueError, "100x100.*320x180"):
            self.load()

    def test_tengri_scene_loads(self):
        config = json.loads(TENGRI.read_text(encoding="utf-8"))
        if not (TENGRI.parent / config["cover"]).exists():
            self.skipTest("art not present")
        with contextlib.redirect_stdout(io.StringIO()):
            scene = load_scene(TENGRI)
        names = [item.name for item in scene.layers]
        self.assertEqual(sum(n.startswith("semboller") for n in names), 16)
        self.assertEqual(set(scene.anchors), {"eye", "staff"})
        self.assertEqual(len(self.layer(scene, "kartal").images), 4)
        self.assertEqual(len(self.layer(scene, "goz").images), 2)
        self.assertTrue(np.any(scene.titles[..., 3] == 255))


if __name__ == "__main__":
    unittest.main()
