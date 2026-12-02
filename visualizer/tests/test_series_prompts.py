import json
import tempfile
import unittest
from pathlib import Path

from visualizer.series.manifest import ROOT, load_god

KAYRA = ROOT / "visualizer" / "series" / "gods" / "kayra-han.json"


def manifest(**changes) -> dict:
    out = {
        "slug": "deneme",
        "name": "Deneme",
        "cover": "art/kapaklar/deneme.png",
        "canvas": [320, 180],
        "layers": [
            {"role": "gok", "name": "gok", "what": "the sky only."},
            {"role": "isik", "name": "agac", "what": "only the tree.", "avoid": "No god."},
            {"role": "ana", "name": "taht", "what": "only the god."},
        ],
    }
    out.update(changes)
    return out


class ManifestTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def load(self, config: dict):
        path = self.folder / "god.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        return load_god(path)

    def test_files_are_numbered_back_to_front(self):
        god = self.load(manifest())
        self.assertEqual([layer.file for layer in god.layers],
                         ["01-gok.png", "02-agac.png", "03-taht.png"])
        self.assertEqual([layer.key for layer in god.layers], ["opaque", "black", "green"])

    def test_folders_follow_the_slug(self):
        god = self.load(manifest())
        self.assertEqual(god.layers_dir, ROOT / "art" / "katmanlar" / "deneme")
        self.assertEqual(god.cover, ROOT / "art" / "kapaklar" / "deneme.png")

    def test_prompt_is_one_line_in_a_fixed_order(self):
        god = self.load(manifest())
        text = god.prompt(god.layers[1])
        self.assertNotIn("\n", text)
        self.assertTrue(text.startswith("Use the attached image as the exact reference"))
        self.assertLess(text.index("Layer: only the tree."), text.index("#000000"))
        self.assertLess(text.index("#000000"), text.index("No god."))
        self.assertNotIn("  ", text)

    def test_every_key_asks_for_its_background(self):
        god = self.load(manifest())
        sky, tree, figure = (god.prompt(layer) for layer in god.layers)
        self.assertNotIn("#00FF00", sky)
        self.assertNotIn("#000000", sky)
        self.assertIn("#000000", tree)
        self.assertIn("#00FF00", figure)

    def test_a_layer_may_word_its_own_background(self):
        config = manifest()
        config["layers"][1]["background"] = "Pure black (#000000) background, truly flat."
        god = self.load(config)
        self.assertIn("truly flat.", god.prompt(god.layers[1]))

    def test_own_background_must_still_name_the_colour(self):
        config = manifest()
        config["layers"][2]["background"] = "Put it on a nice meadow."
        with self.assertRaisesRegex(ValueError, "taht.*#00FF00"):
            self.load(config)

    def test_unknown_role_is_named(self):
        config = manifest()
        config["layers"][0]["role"] = "deniz"
        with self.assertRaisesRegex(ValueError, "deniz"):
            self.load(config)

    def test_missing_key_is_named(self):
        config = manifest()
        del config["cover"]
        with self.assertRaisesRegex(ValueError, "cover"):
            self.load(config)

    def test_same_layer_name_twice_is_refused(self):
        config = manifest()
        config["layers"][2]["name"] = "gok"
        with self.assertRaisesRegex(ValueError, "gok"):
            self.load(config)

    def test_slug_cannot_leave_the_art_folder(self):
        with self.assertRaisesRegex(ValueError, "slug"):
            self.load(manifest(slug="../disari"))


class KayraHanManifestTests(unittest.TestCase):
    def test_layers_in_template_order_then_title_and_ornament(self):
        god = load_god(KAYRA)
        self.assertEqual([layer.role for layer in god.layers],
                         ["gok", "isik", "bulut", "uzak", "ana", "isik", "isik"])
        self.assertEqual([layer.name for layer in god.layers][-2:], ["baslik", "ornament"])
        self.assertEqual(god.slug, "kayra-han")

    def test_repo_file_holds_no_personal_path(self):
        text = KAYRA.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"[A-Za-z]:\\\\|/Users/")


if __name__ == "__main__":
    unittest.main()
