import itertools
import unittest

import cv2
import numpy as np

from visualizer.symbols import LETTERS, MEDALLIONS, SUPERSAMPLE, draw_symbol

SHAPES = list(MEDALLIONS) + list(LETTERS)


class SymbolTests(unittest.TestCase):
    def test_six_letters_of_kok_tengri(self):
        self.assertEqual(set(LETTERS), set("\U00010C1A\U00010C07\U00010C45"
                                           "\U00010C2D\U00010C3C\U00010C03"))

    def test_ten_medallions_reach_their_radius_and_no_further(self):
        self.assertEqual(set(MEDALLIONS), {"ram_horn", "swirl", "star", "eye", "tree",
                                           "wolf_mouth", "drum", "sun", "spiral", "hooks"})
        for shape in MEDALLIONS:
            core = draw_symbol(shape, 40)[..., 0]
            rows, columns = np.nonzero(core > 128)
            half = core.shape[0] / 2
            reach = np.hypot(columns - half, rows - half).max() / (40 * SUPERSAMPLE)
            self.assertTrue(0.85 < reach < 1.05, f"{shape}: {reach:.2f}")

    def test_every_shape_has_a_solid_line_inside_a_halo(self):
        for shape in SHAPES:
            for radius in (17, 40):
                sprite = draw_symbol(shape, radius)
                core, halo = sprite[..., 0], sprite[..., 3]
                self.assertEqual(sprite.shape[0], sprite.shape[1])
                self.assertGreaterEqual(sprite.shape[0], 2 * radius * SUPERSAMPLE)
                self.assertEqual(core.max(), 255, shape)
                np.testing.assert_array_equal(sprite[..., 1], core)
                # Strokes at least five sprite pixels wide survive this.
                solid = cv2.erode((core > 128).astype(np.uint8), np.ones((5, 5)))
                self.assertGreater(solid.sum(), 20, shape)
                self.assertGreater(((halo > 20) & (core == 0)).sum(), (core > 128).sum() / 2)
                edge = np.concatenate([halo[0], halo[-1], halo[:, 0], halo[:, -1]])
                self.assertLess(edge.max(), 8, shape)

    def test_the_sixteen_shapes_differ(self):
        sprites = [draw_symbol(shape, 30)[..., 0].astype(int) for shape in SHAPES]
        for a, b in itertools.combinations(sprites, 2):
            self.assertGreater((np.abs(a - b) > 128).sum(), 200)

    def test_unknown_shape_is_named(self):
        for shape in ("wheel-0", "dragon"):
            with self.assertRaisesRegex(ValueError, shape):
                draw_symbol(shape, 20)


if __name__ == "__main__":
    unittest.main()
