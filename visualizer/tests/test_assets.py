import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from visualizer.assets import (extract_symbols, extract_titles, inbetweens, load_layer,
                               split_sprites)

SCREEN = (3, 249, 2)


class LayerKeyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def save(self, name, image):
        path = self.folder / name
        image.save(path)
        return path

    def green_square(self):
        image = Image.new("RGB", (100, 100), SCREEN)
        ImageDraw.Draw(image).rectangle((25, 25, 74, 74), fill=(20, 30, 90))
        return self.save("kare.png", image.filter(ImageFilter.GaussianBlur(0.8)))

    def test_green_removed_without_fringe(self):
        a = load_layer(self.green_square(), "green")
        self.assertEqual(a.shape, (100, 100, 4))
        self.assertEqual(a[0, 0, 3], 0)
        self.assertEqual(a[50, 50, 3], 255)
        np.testing.assert_allclose(a[50, 50, :3], (20, 30, 90), atol=2)
        edge = (a[..., 3] > 0) & (a[..., 3] < 255)
        self.assertGreater(edge.sum(), 0)
        red, green, blue = (a[edge, i].astype(int) for i in range(3))
        self.assertTrue(np.all(green <= np.maximum(red, blue) + 1))
        self.assertTrue(np.all(a[..., :3].max(axis=2).astype(int) <= a[..., 3].astype(int) + 1))

    def test_rim_takes_the_colour_from_inside(self):
        image = Image.new("RGB", (100, 100), SCREEN)
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 25, 74, 74), fill=(120, 40, 170))  # off-colour two pixel rim
        draw.rectangle((27, 27, 72, 72), fill=(60, 110, 190))
        a = load_layer(self.save("sirt.png", image.filter(ImageFilter.GaussianBlur(0.8))), "green")
        visible = a[..., 3] > 60
        straight = a[visible][:, :3] * 255.0 / a[visible][:, 3:]
        self.assertLess(np.abs(straight - (60, 110, 190)).max(), 25)

    def test_thin_gold_stays_gold_instead_of_turning_pink(self):
        image = Image.new("RGB", (100, 100), SCREEN)
        draw = ImageDraw.Draw(image)
        draw.rectangle((30, 40, 70, 80), fill=(210, 180, 80))
        for x in range(32, 70, 8):  # tips too thin to borrow a colour from inside
            draw.rectangle((x, 15, x + 2, 40), fill=(210, 180, 80))
        a = load_layer(self.save("altin.png", image.filter(ImageFilter.GaussianBlur(0.8))), "green")
        visible = a[a[..., 3] > 80].astype(float)
        red, green, blue = visible[:, 0], visible[:, 1], visible[:, 2]
        self.assertGreater((green / red).min(), 0.75)
        self.assertTrue(np.all(green <= np.maximum(red, blue) + 1))

    def test_thin_grey_branches_stay_grey_instead_of_turning_pink(self):
        image = Image.new("RGB", (100, 100), SCREEN)
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 70, 90, 90), fill=(95, 98, 110))  # cool grey trunk
        for x in range(14, 86, 9):  # twigs too thin to borrow a colour from inside
            draw.line((x, 70, x + 6, 10), fill=(95, 98, 110), width=2)
        a = load_layer(self.save("dal.png", image.filter(ImageFilter.GaussianBlur(0.8))), "green")
        visible = a[a[..., 3] > 80].astype(float)
        red, green, blue = visible[:, 0], visible[:, 1], visible[:, 2]
        self.assertGreater((green / np.maximum(red, blue)).min(), 0.7)
        self.assertTrue(np.all(green <= np.maximum(red, blue) + 1))

    def test_thin_shapes_survive(self):
        image = Image.new("RGB", (100, 100), SCREEN)
        ImageDraw.Draw(image).rectangle((20, 48, 80, 53), fill=(70, 40, 140))  # a thin fringe
        a = load_layer(self.save("ince.png", image), "green")
        self.assertEqual(a[50, 50, 3], 255)
        np.testing.assert_allclose(a[50, 50, :3], (70, 40, 140), atol=3)

    def test_wrong_background_names_file(self):
        path = self.save("beyaz.png", Image.new("RGB", (40, 40), (255, 255, 255)))
        with self.assertRaisesRegex(ValueError, "beyaz.png: no green background"):
            load_layer(path, "green")
        with self.assertRaisesRegex(ValueError, "beyaz.png: background is not black"):
            load_layer(path, "black")

    def test_transparent_png_used_as_is(self):
        image = Image.new("RGBA", (40, 40), (200, 100, 50, 0))
        ImageDraw.Draw(image).rectangle((10, 10, 29, 29), fill=(200, 100, 50, 255))
        a = load_layer(self.save("saydam.png", image), "green")
        np.testing.assert_array_equal(a[..., 3], np.asarray(image)[..., 3])
        np.testing.assert_array_equal(a[0, 0], (0, 0, 0, 0))
        np.testing.assert_array_equal(a[20, 20], (200, 100, 50, 255))

    def test_black_layer_floor(self):
        image = Image.new("RGB", (40, 40), (5, 5, 5))
        ImageDraw.Draw(image).rectangle((18, 18, 21, 21), fill=(220, 120, 255))
        a = load_layer(self.save("isik.png", image), "black")
        np.testing.assert_array_equal(a[0, 0], (0, 0, 0, 0))
        self.assertGreater(a[19, 19, 0], 200)
        self.assertEqual(a[19, 19, 3], 255)

    def test_opaque_layer_and_missing_file(self):
        path = self.save("gok.png", Image.new("RGB", (8, 8), (1, 2, 3)))
        np.testing.assert_array_equal(load_layer(path, "opaque")[0, 0], (1, 2, 3, 255))
        with self.assertRaisesRegex(FileNotFoundError, "yok.png"):
            load_layer(self.folder / "yok.png", "opaque")


class SpriteTests(unittest.TestCase):
    def sheet(self, blobs):
        a = np.zeros((60, 400, 4), np.uint8)
        for i in range(blobs):
            a[10 + i * 5:30 + i * 5, 20 + i * 90:60 + i * 90 + i * 4] = 255
        return a

    def test_split_four_sprites(self):
        parts = split_sprites(self.sheet(4), 4, "k.png")
        self.assertEqual(len(parts), 4)
        self.assertEqual(len({p.shape for p in parts}), 1)

    def test_split_aligns_heads(self):
        heads = [(25, 12), (115, 17), (205, 22), (295, 27)]
        parts = split_sprites(self.sheet(4), 4, "k.png", heads)
        tops = {tuple(np.argwhere(p[..., 3] > 0).min(axis=0)) for p in parts}
        self.assertEqual(len(tops), 1)

    def test_wrong_sprite_count(self):
        with self.assertRaisesRegex(ValueError, "expected 4 sprites, found 3 in k.png"):
            split_sprites(self.sheet(3), 4, "k.png")


class InbetweenTests(unittest.TestCase):
    def poses(self):
        """A feathered bar that sits left in the first pose and a little right in the second."""
        grain = np.random.default_rng(3).integers(120, 255, (20, 30))
        out = []
        for left in (20, 32):
            pose = np.zeros((40, 120, 4), np.uint8)
            pose[10:30, left:left + 30, :3] = grain[..., None]
            pose[10:30, left:left + 30, 3] = 255
            out.append(pose)
        return out

    def test_draws_poses_between_each_two(self):
        a, b = self.poses()
        out = inbetweens([a, b, a], 3)
        self.assertEqual(len(out), 9)  # 3 poses and 3 between each two
        np.testing.assert_array_equal(out[0], a)
        np.testing.assert_array_equal(out[4], b)
        np.testing.assert_array_equal(out[8], a)

    def test_the_shape_travels_from_one_pose_to_the_next(self):
        a, b = self.poses()
        out = inbetweens([a, b], 3)
        centres = [np.average(np.arange(120), weights=pose[..., 3].sum(axis=0) + 1e-9)
                   for pose in out]
        self.assertEqual(centres, sorted(centres))
        steps = np.diff(centres)
        self.assertLess(steps.max(), 1.6 * steps.min())  # about evenly spaced
        # Drawn as a whole, not as two faint copies fading over each other.
        half = out[2][..., 3]
        self.assertGreater(half[12:28, 34:46].mean(), 200)
        self.assertLess(half[12:28, 21:24].mean(), 70)  # nothing left of where it has got to
        self.assertLess(half[12:28, 58:61].mean(), 70)

    def test_no_poses_in_between_leaves_them_as_they_are(self):
        a, b = self.poses()
        self.assertEqual(len(inbetweens([a, b], 0)), 2)


class ExtractTests(unittest.TestCase):
    def test_symbol_lifted(self):
        rng = np.random.default_rng(2)
        cover = np.zeros((120, 160, 3), np.uint8)
        cover[..., 2] = rng.integers(60, 90, (120, 160))
        cover[58:61, 40:81] = 235
        cover[40:81, 59:62] = 235
        (sprite,) = extract_symbols(cover, [{"at": [60, 59], "radius": 24}])
        self.assertEqual(sprite.shape, (56, 56, 4))
        self.assertGreater(sprite[28, 14, 0], 150)  # on the arm of the cross
        self.assertEqual(sprite[6, 6, 3], 0)  # outside the radius

    def test_titles_keep_exact_pixels(self):
        cover = np.full((100, 200, 3), 12, np.uint8)
        cover[30:60, 40:90] = (230, 225, 240)
        cover[70:72, 150:152] = 255  # speckle
        titles = extract_titles(cover, [[10, 10, 190, 90]])
        self.assertEqual(titles.shape, (100, 200, 4))
        solid = titles[..., 3] == 255
        self.assertTrue(solid[45, 65])
        np.testing.assert_array_equal(titles[solid][:, :3], cover[solid])
        self.assertEqual(titles[71, 151, 3], 0)
        self.assertEqual(titles[5, 5, 3], 0)

    def test_a_halo_keeps_the_dark_bevel_of_the_letters(self):
        cover = np.full((100, 200, 3), 12, np.uint8)
        cover[30:60, 40:90] = 30  # the letter's dark shaded edge
        cover[34:56, 44:86] = (230, 225, 240)
        plain = extract_titles(cover, [[10, 10, 190, 90]])
        haloed = extract_titles(cover, [{"box": [10, 10, 190, 90], "halo": 6}])
        self.assertLess(plain[31, 41, 3], 128)
        self.assertEqual(haloed[31, 41, 3], 255)
        np.testing.assert_array_equal(haloed[31, 41, :3], cover[31, 41])
        self.assertEqual(haloed[45, 100, 3], 0)  # far from the letter, still the sky
        self.assertEqual(haloed[5, 5, 3], 0)
        self.assertTrue(0 < haloed[45, 37, 3] < 255)  # the halo fades out, no hard rim

    def test_a_round_region_takes_a_ring_whole_and_leaves_the_corners(self):
        cover = np.full((100, 200, 3), 12, np.uint8)
        rows, columns = np.mgrid[0:100, 0:200]
        ring = np.abs(np.hypot(columns - 100, rows - 50) - 20) < 2.5
        cover[ring] = 240
        cover[26:33, 76:83] = 240  # a neighbour inside the bounding box, outside the circle
        cover[10:20, 60:120] = 240  # lettering from another region, partly overlapped
        titles = extract_titles(cover, [[55, 5, 125, 22], {"circle": [100, 50, 24]}])
        for y, x in ((30, 100), (70, 100), (50, 80), (50, 120)):
            self.assertEqual(titles[y, x, 3], 255, (y, x))
        self.assertEqual(titles[29, 79, 3], 0)
        self.assertEqual(titles[15, 90, 3], 255)


if __name__ == "__main__":
    unittest.main()
