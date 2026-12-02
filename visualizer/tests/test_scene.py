import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.scene import load_scene
from visualizer.tests.synth import colour_config, write_scene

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

    def test_a_flyer_keeps_some_poses_and_draws_more_between_them(self):
        def change(config):
            entry = next(item for item in config["layers"] if item["name"] == "bird")
            entry.update(poses=3, inbetween=2)

        self.edit(change)
        scene, _ = self.load()
        self.assertEqual(len(self.layer(scene, "bird").images), 7)  # 3 poses, 2 between each two

    def with_looks(self, name="glow", **changes):
        looks = {"every_bars": 8, "glide_bars": 2, "dip": 0.4, "rest": 0.65, "variants": [
            {"gamma": 1.0, "strength": 1.0, "fade": 0.0},
            {"gamma": 1.0, "strength": 0.5, "fade": 0.0}]}
        looks.update(changes)

        def change(config):
            entry = next(item for item in config["layers"] if item["name"] == name)
            entry.pop("closed", None)
            entry.pop("effects", None)
            entry["looks"] = {key: value for key, value in looks.items() if value is not None}

        self.edit(change)

    def test_a_layer_with_looks_is_painted_once_for_each(self):
        self.with_looks()
        scene, _ = self.load()
        layer = self.layer(scene, "glow")
        self.assertEqual(len(layer.images), 2)
        self.assertLess(layer.images[1].sum(), 0.7 * layer.images[0].sum())
        self.assertEqual(layer.looks["every_bars"], 8)
        self.assertIsNone(self.layer(scene, "sky").looks)

    def test_looks_need_all_their_settings(self):
        self.with_looks(dip=None)
        with self.assertRaisesRegex(ValueError, "looks.dip"):
            self.load()

    def test_looks_need_light_on_black(self):
        self.with_looks("ground")
        with self.assertRaisesRegex(ValueError, "looks"):
            self.load()

    def test_symbol_group_scale_and_strength(self):
        self.edit(lambda c: c["layers"][1].update(scale=1.5, opacity=1.7))
        scene, _ = self.load()
        symbol = self.layer(scene, "symbols-1")
        self.assertEqual((symbol.scale, symbol.opacity), (1.5, 1.7))

    def test_a_shield_layer_keeps_the_band_off_its_painting(self):
        scene, _ = self.load()
        self.assertEqual(scene.band_mask.shape, (180, 320))
        self.assertEqual(scene.band_mask[70, 150], 0)
        self.assertEqual(scene.band_mask[20, 160], scene.titles[20, 160, 3])

        self.edit(lambda c: c["layers"][2].update(shield=True))
        scene, _ = self.load()
        # glow: its point (50, 50) sits at (160, 70); the disc spans x 132..188.
        self.assertGreater(scene.band_mask[70, 150], 150)
        self.assertEqual(scene.band_mask[170, 10], 0)
        self.assertEqual(scene.band_mask[20, 160], scene.titles[20, 160, 3])

    def test_erase_clears_parts_of_a_painting(self):
        self.edit(lambda c: c["layers"][2].update(erase=[[40, 30, 100, 100]]))
        scene, _ = self.load()
        image = self.layer(scene, "glow").images[0]
        self.assertEqual(image[30:, 40:].max(), 0)
        self.assertGreater(image[50, 30, 3], 0)

    def test_a_shadow_darkens_around_a_painting(self):
        scene, _ = self.load()
        plain = self.layer(scene, "glow").images[0]
        self.assertEqual(plain[50, 12, 3], 0)  # beside the disc
        self.edit(lambda c: c["layers"][2].update(shadow=0.8))
        scene, _ = self.load()
        shaded = self.layer(scene, "glow").images[0]
        self.assertGreater(shaded[50, 12, 3], 40)
        np.testing.assert_array_equal(shaded[..., :3], plain[..., :3])

    def test_the_bead_circle_gives_its_radius(self):
        scene, _ = self.load()
        self.assertIsNone(scene.bead_radius)
        self.edit(lambda c: c["titles"]["boxes"].append({"circle": [160, 165, 12]}))
        scene, _ = self.load()
        self.assertEqual(scene.bead_radius, 12.0)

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

    def test_tint_colours_and_motif_are_optional(self):
        scene, _ = self.load()
        self.assertEqual((scene.colours, scene.motif, self.layer(scene, "sky").tint),
                         (None, (), 0.0))
        self.edit(lambda c: c.update(colours=colour_config(), motif=["eye", "tree"]))
        self.edit(lambda c: c["layers"][0].update(tint=0.5))
        scene, _ = self.load()
        self.assertEqual(scene.colours["hue"]["violet"], 25)
        self.assertEqual((scene.motif, scene.motif_height), (("eye", "tree"), 1.0))
        self.edit(lambda c: c.update(motif_height=0.7))
        self.assertEqual(self.load()[0].motif_height, 0.7)
        self.assertEqual(self.layer(scene, "sky").tint, 0.5)

    def test_missing_colour_is_named(self):
        self.edit(lambda c: c.update(colours=colour_config()))
        self.edit(lambda c: c["colours"].pop("violet"))
        with self.assertRaisesRegex(ValueError, "colours.violet"):
            self.load()

    def test_motif_needs_colours(self):
        self.edit(lambda c: c.update(motif=["eye"]))
        with self.assertRaisesRegex(ValueError, "motif needs 'colours'"):
            self.load()

    def test_unknown_motif_and_too_many_are_refused(self):
        self.edit(lambda c: c.update(colours=colour_config(), motif=["eye", "dragon"]))
        with self.assertRaisesRegex(ValueError, "unknown motif 'dragon'"):
            self.load()
        self.edit(lambda c: c.update(motif=["eye"] * 6))
        with self.assertRaisesRegex(ValueError, "at most 5 motifs"):
            self.load()

    def drawn(self, shape):
        group = {"name": "signs", "draw": "symbols", "scale": 1.2,
                 "items": [{"at": [60, 60], "radius": 16, "shape": shape,
                            "motions": [{"kind": "spin", "turn": 24}]}]}
        self.edit(lambda c: c["layers"].__setitem__(1, group))

    def test_drawn_symbols(self):
        self.drawn("star")
        scene, _ = self.load()
        sign = self.layer(scene, "signs-1")
        self.assertEqual((sign.blend, sign.target, sign.effects), ("add", (60, 60), {"halo": True}))
        self.assertAlmostEqual(sign.scale, 0.4)
        half = sign.images[0].shape[0] // 2
        self.assertEqual((sign.origin, sign.pivot), ((half, half), (half, half)))
        self.assertEqual(sign.motions[0]["kind"], "spin")

    def test_unknown_drawn_shape_names_the_group(self):
        self.drawn("dragon")
        with self.assertRaisesRegex(ValueError, "signs.*dragon"):
            self.load()

    def test_tengri_scene_loads(self):
        config = json.loads(TENGRI.read_text(encoding="utf-8"))
        if not (TENGRI.parent / config["cover"]).exists():
            self.skipTest("art not present")
        with contextlib.redirect_stdout(io.StringIO()):
            scene = load_scene(TENGRI)
        names = [item.name for item in scene.layers]
        self.assertEqual(sum(n.startswith("semboller") for n in names), 16)
        for item in scene.layers:
            if item.name.startswith("semboller"):  # they drift and turn, but never pulse
                kinds = {motion["kind"] for motion in item.motions}
                self.assertNotIn("kick_flare", kinds)
                self.assertEqual([motion["surge"] for motion in item.motions
                                  if motion["kind"] in ("spin", "flip")], [4])
        self.assertEqual(set(scene.anchors), {"eye", "staff"})
        self.assertNotIn("kartal", names)  # the eagle was taken out
        self.assertEqual(len(self.layer(scene, "goz").images), 2)
        self.assertTrue(np.any(scene.titles[..., 3] == 255))


if __name__ == "__main__":
    unittest.main()
