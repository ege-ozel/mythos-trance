import unittest

import numpy as np
from PIL import Image, ImageDraw

from visualizer.stars import star_map


def picture():
    image = Image.new("RGB", (200, 120))
    draw = ImageDraw.Draw(image)
    draw.rectangle((30, 30, 33, 33), fill=(180, 180, 180))
    draw.rectangle((90, 30, 93, 33), fill=(180, 180, 180))
    draw.line((20, 60, 180, 100), fill=(220, 220, 220), width=3)  # filament
    draw.rectangle((130, 10, 170, 45), fill=(220, 220, 220))  # large bright patch
    return np.asarray(image)


class StarMapTests(unittest.TestCase):
    def test_finds_points_only(self):
        stars = star_map(picture())
        self.assertEqual(stars.shape, (120, 200, 2))
        self.assertEqual(stars.dtype, np.uint8)
        self.assertTrue(np.all(stars[30:34, 30:34, 0] == 255))
        self.assertTrue(np.all(stars[55:, :, 0] == 0))  # the filament
        self.assertTrue(np.all(stars[10:46, 130:171, 0] == 0))  # the patch
        self.assertTrue(np.all(stars[:20, :100, 0] == 0))

    def test_each_point_has_one_phase_of_its_own(self):
        stars = star_map(picture())
        first, second = stars[30:34, 30:34, 1], stars[30:34, 90:94, 1]
        self.assertEqual(np.ptp(first), 0)
        self.assertEqual(np.ptp(second), 0)
        self.assertNotEqual(first[0, 0], second[0, 0])

    def test_same_picture_same_map(self):
        np.testing.assert_array_equal(star_map(picture()), star_map(picture()))

    def test_dark_picture_has_no_stars(self):
        self.assertFalse(star_map(np.zeros((50, 60, 3), np.uint8)).any())


if __name__ == "__main__":
    unittest.main()
