import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.scene import load_scene
from visualizer.series.manifest import ROOT, load_god
from visualizer.series.starter import draft_scene, placeholders, starter_scene, write_scene
from visualizer.tests.test_series_prompts import manifest


class StarterSceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.cover = self.folder / "cover.png"
        Image.new("RGB", (320, 180), (60, 50, 40)).save(self.cover)
        path = self.folder / "god.json"
        path.write_text(json.dumps(manifest(cover=str(self.cover))), encoding="utf-8")
        self.god = load_god(path)
        self.scene_path = self.folder / "scenes" / "deneme.json"

    def load(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return load_scene(self.scene_path, **kwargs)

    def test_paths_are_relative_to_the_scene_file(self):
        path = self.folder / "repo.json"
        path.write_text(json.dumps(manifest()), encoding="utf-8")
        god = load_god(path)
        scene_path = ROOT / "visualizer" / "scenes" / "deneme.json"  # not written
        config = starter_scene(god, scene_path)
        self.assertEqual(config["layers_dir"], "../../art/katmanlar/deneme")
        self.assertEqual(config["cover"], "../../art/kapaklar/deneme.png")

    def test_starter_loads_with_placeholder_layers(self):
        write_scene(self.god, self.scene_path)
        drafts = self.folder / "taslak"
        placeholders(self.god, drafts)
        scene = self.load(layers_dir=drafts)
        names = [layer.name for layer in scene.layers]
        self.assertEqual([name for name in names if not name.startswith("semboller")],
                         ["gok", "agac", "taht"])
        self.assertIn("eye", scene.anchors)
        self.assertIn("staff", scene.anchors)
        self.assertIsNotNone(scene.colours)
        self.assertTrue(scene.motif)

    def test_placeholders_show_the_cover_once(self):
        drafts = self.folder / "taslak"
        placeholders(self.god, drafts)
        with Image.open(drafts / "01-gok.png") as sky:
            self.assertEqual(sky.getpixel((10, 10))[:3], (60, 50, 40))
        with Image.open(drafts / "03-taht.png") as figure:
            self.assertEqual(int(np.asarray(figure)[..., 3].max()), 0)

    def test_symbols_sit_behind_the_figure(self):
        config = starter_scene(self.god, self.scene_path)
        names = [layer["name"] for layer in config["layers"]]
        self.assertLess(names.index("semboller"), names.index("taht"))
        self.assertGreater(names.index("semboller"), names.index("agac"))

    def test_symbols_never_answer_the_kick(self):
        config = starter_scene(self.god, self.scene_path)
        symbols = next(layer for layer in config["layers"] if layer["name"] == "semboller")
        kinds = {motion["kind"] for item in symbols["items"] for motion in item["motions"]}
        self.assertNotIn("kick_flare", kinds)

    def test_manifest_scene_values_win(self):
        config = manifest(cover=str(self.cover), scene={"bead": [100, 150], "motif": ["eye"]})
        path = self.folder / "god2.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        out = starter_scene(load_god(path), self.scene_path)
        self.assertEqual((out["bead"], out["motif"]), ([100, 150], ["eye"]))

    def test_existing_scene_is_not_overwritten(self):
        write_scene(self.god, self.scene_path)
        self.scene_path.write_text("{}", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            write_scene(self.god, self.scene_path)
        write_scene(self.god, self.scene_path, force=True)
        self.assertIn("layers", json.loads(self.scene_path.read_text(encoding="utf-8")))

    def test_draft_scene_holds_the_cover_still(self):
        write_scene(self.god, self.scene_path)
        before = self.scene_path.read_bytes()
        drafts = self.folder / "taslak"
        placeholders(self.god, drafts)
        path = draft_scene(self.scene_path, drafts)
        with contextlib.redirect_stdout(io.StringIO()):
            scene = load_scene(path)  # no --layers needed
        sky = scene.layers[0]
        self.assertEqual((sky.scale, sky.motions, sky.effects), (1.0, [], {}))
        self.assertEqual(self.scene_path.read_bytes(), before)

    def test_placeholders_do_not_cover_real_layers(self):
        drafts = self.folder / "taslak"
        drafts.mkdir()
        (drafts / "03-taht.png").write_bytes(b"real")
        placeholders(self.god, drafts)
        self.assertEqual((drafts / "03-taht.png").read_bytes(), b"real")


class KayraHanSceneTests(unittest.TestCase):
    """The checked-in scene must agree with the manifest it came from."""

    def test_scene_lists_the_manifest_files(self):
        god = load_god(ROOT / "visualizer" / "series" / "gods" / "kayra-han.json")
        config = json.loads((ROOT / "visualizer" / "scenes" / "kayra-han.json")
                            .read_text(encoding="utf-8"))
        # Light layers cut in code from a figure layer are listed under scene.code_cut, not as GPT layers.
        coded = set(god.scene.get("code_cut", []))
        files = {layer["file"]: layer["key"] for layer in config["layers"]
                 if "file" in layer and layer["file"] not in coded}
        # The manifest may swap a layer's painting for a newer one.
        changed = god.scene.get("layers", {})
        self.assertEqual(files, {changed.get(layer.name, {}).get("file", layer.file): layer.key
                                 for layer in god.layers})
        self.assertEqual(tuple(config["canvas"]), god.canvas)

    def test_symbols_do_not_pulse(self):
        config = json.loads((ROOT / "visualizer" / "scenes" / "kayra-han.json")
                            .read_text(encoding="utf-8"))
        # The painted medallions replaced the drawn symbols; any that come back must still not pulse.
        kinds = {motion["kind"] for layer in config["layers"] if layer.get("draw") == "symbols"
                 for item in layer["items"] for motion in item["motions"]}
        self.assertLessEqual(kinds, {"spin", "flip", "drift"})


if __name__ == "__main__":
    unittest.main()
