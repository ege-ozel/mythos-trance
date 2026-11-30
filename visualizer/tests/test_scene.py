import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.scene import FOG, LOCK, NEBULA, SKY, load_scene
from visualizer.tests.synth import write_scene

TENGRI = Path(__file__).resolve().parents[1] / "scenes" / "tengri.json"


class SceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = write_scene(self.folder)

    def at(self, scene, channel, x, y):
        """Mask value at a point given in source pixels."""
        return int(scene.masks[round(y * 1080 / 470), round(x * 1920 / 836), channel])

    def edit(self, change):
        config = json.loads(self.path.read_text(encoding="utf-8"))
        change(config)
        self.path.write_text(json.dumps(config), encoding="utf-8")

    def test_output_shapes(self):
        scene = load_scene(self.path)
        self.assertEqual(scene.image.shape, (1080, 1920, 3))
        self.assertEqual(scene.masks.shape, (1080, 1920, 4))
        self.assertEqual(scene.image.dtype, np.uint8)
        self.assertEqual(scene.masks.dtype, np.uint8)

    def test_letters_locked_background_not(self):
        scene = load_scene(self.path)
        self.assertEqual(self.at(scene, LOCK, 330, 40), 255)
        self.assertEqual(self.at(scene, LOCK, 150, 40), 0)

    def test_shapes_are_not_warped(self):
        scene = load_scene(self.path)
        self.assertEqual(self.at(scene, NEBULA, 418, 180), 0)
        self.assertEqual(self.at(scene, NEBULA, 430, 330), 0)
        self.assertGreater(self.at(scene, NEBULA, 150, 200), 200)

    def test_sky_and_fog_regions(self):
        scene = load_scene(self.path)
        self.assertGreater(self.at(scene, SKY, 150, 200), 200)
        self.assertEqual(self.at(scene, SKY, 330, 40), 0)
        self.assertEqual(self.at(scene, SKY, 150, 440), 0)
        self.assertGreater(self.at(scene, FOG, 150, 345), 200)
        self.assertEqual(self.at(scene, FOG, 430, 345), 0)
        self.assertEqual(self.at(scene, FOG, 150, 200), 0)

    def test_points_scale_to_output(self):
        scene = load_scene(self.path)
        sx, sy = 1920 / 836, 1080 / 470
        np.testing.assert_allclose(scene.eye, (418 * sx, 180 * sy))
        np.testing.assert_allclose(scene.staff, (430 * sx, 300 * sy))
        np.testing.assert_allclose(scene.bead, (418 * sx, 430 * sy))
        self.assertAlmostEqual(scene.iris_radius, 40 * sx)
        self.assertAlmostEqual(scene.spectrum["inner"], 26 * sx)
        self.assertAlmostEqual(scene.spectrum["outer"], 260 * sx)
        self.assertAlmostEqual(scene.spectrum["half_height"], 15 * sy)
        self.assertEqual(scene.effects["ring_reach"], 520.0)

    def test_missing_image_names_path(self):
        (self.folder / "art.png").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "art.png"):
            load_scene(self.path)

    def test_missing_key_names_key(self):
        self.edit(lambda c: c["points"].pop("eye"))
        with self.assertRaisesRegex(ValueError, "points.eye"):
            load_scene(self.path)

    def test_missing_effect_names_key(self):
        self.edit(lambda c: c["effects"].pop("ring_speed"))
        with self.assertRaisesRegex(ValueError, "effects.ring_speed"):
            load_scene(self.path)

    def test_wrong_image_size(self):
        other = self.folder / "small.png"
        Image.new("RGB", (100, 100)).save(other)
        with self.assertRaisesRegex(ValueError, "100.*836"):
            load_scene(self.path, other)

    def test_tengri_config(self):
        config = json.loads(TENGRI.read_text(encoding="utf-8"))
        if not (TENGRI.parent / config["image"]).exists():
            self.skipTest("cover art not present")
        scene = load_scene(TENGRI)
        self.assertEqual(scene.image.shape, (1080, 1920, 3))
        self.assertEqual(scene.masks[round(scene.eye[1]), round(scene.eye[0]), NEBULA], 0)
        sx, sy = 1920 / 1672, 1080 / 941
        for x0, y0, x1, y1 in config["masks"]["title_boxes"]:
            box = scene.masks[round(y0 * sy):round(y1 * sy), round(x0 * sx):round(x1 * sx), LOCK]
            covered = (box > 127).mean()
            self.assertTrue(0.01 <= covered <= 0.40, f"lock covers {covered:.1%}")


if __name__ == "__main__":
    unittest.main()
