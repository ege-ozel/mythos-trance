"""Find the stars of a painting once, so the shader can twinkle each one as a whole."""
import numpy as np
from scipy import ndimage

_WINDOW = 9  # anything narrower than this stands out from its surroundings
_CONTRAST = 0.12
_MAX_SIZE = 10  # longer shapes are filaments or ornaments, not stars
_MIN_FILL = 0.4


def star_map(image: np.ndarray) -> np.ndarray:
    """(H, W, 2) uint8: how much of each star pixel stands out, and one value per star.

    The first channel is the fraction of the pixel's light that is above the sky
    around it, so dimming a star never digs a hole darker than that sky.
    """
    luminance = image.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255.0
    excess = luminance - ndimage.grey_opening(luminance, size=_WINDOW)
    labels, count = ndimage.label(excess > _CONTRAST, structure=np.ones((3, 3)))
    areas = np.bincount(labels.ravel(), minlength=count + 1)

    is_star = np.zeros(count + 1, dtype=bool)
    for label, (rows, columns) in enumerate(ndimage.find_objects(labels), 1):
        height, width = rows.stop - rows.start, columns.stop - columns.start
        is_star[label] = (height <= _MAX_SIZE and width <= _MAX_SIZE
                          and areas[label] >= _MIN_FILL * height * width)

    # Grow each star by a pixel so its soft edge moves with it.
    stars = ndimage.grey_dilation(np.where(is_star[labels], labels, 0), size=3)
    values = np.random.default_rng(0).permutation(count + 1) % 256
    out = np.zeros((*luminance.shape, 2), dtype=np.uint8)
    share = np.clip(excess / np.maximum(luminance, 1e-6), 0.0, 1.0)
    out[:, :, 0] = np.where(stars > 0, np.round(share * 255), 0)
    out[:, :, 1] = np.where(stars > 0, values[stars], 0)
    return out
