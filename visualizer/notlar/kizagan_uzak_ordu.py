"""Kızagan'ın ufkunu uzak asker sıralarıyla doldurur.

Asker resminden kesitler küçültülüp ufka yan yana dizilir; uzaktakiler daha koyu ve kızıl
puslu olur.

    python visualizer/notlar/kizagan_uzak_ordu.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from visualizer.assets import load_layer  # noqa: E402

FOLDER = ROOT / "art" / "katmanlar" / "kizagan"
HAZE = np.array([52.0, 9.0, 8.0])

army = load_layer(FOLDER / "04-askerler.png", "green").astype(np.float32)  # premultiplied
# Two ordinary groups of soldiers, without the big shield bearers.
groups = [army[470:850, 0:215], army[490:830, 440:640], army[470:850, 1500:1668]]

rng = np.random.default_rng(7)
canvas = np.zeros((941, 1672, 4), np.float32)
# (feet line, size, brightness, haze share): farthest first
for feet, size, light, haze in ((668, 0.26, 0.55, 0.55), (700, 0.36, 0.65, 0.4), (742, 0.50, 0.75, 0.25)):
    x = -40.0
    while x < 1672:
        part = groups[rng.integers(len(groups))]
        if rng.random() < 0.5:
            part = part[:, ::-1]
        scale = size * rng.uniform(0.9, 1.1)
        small = cv2.resize(part, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        h, w = small.shape[:2]
        # soft sides, so no group ends in a straight cut
        ramp = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (0.22 * w), 0, 1)
        small = small * ramp[None, :, None]
        alpha = small[..., 3:] / 255.0
        small = np.dstack([small[..., :3] * light * (1 - haze) + HAZE * haze * alpha, small[..., 3]])
        top = int(feet - h + rng.uniform(-6, 6))
        left = int(x)
        x0, x1 = max(left, 0), min(left + w, 1672)
        y0, y1 = max(top, 0), min(top + h, 941)
        if x1 > x0 and y1 > y0:
            piece = small[y0 - top:y1 - top, x0 - left:x1 - left]
            under = canvas[y0:y1, x0:x1]
            canvas[y0:y1, x0:x1] = piece + under * (1 - piece[..., 3:] / 255.0)
        x += w * 0.62

# the feet sink into the smoke of the field
rows = np.arange(941, dtype=np.float32)[:, None, None]
canvas *= np.clip((745 - rows) / 40, 0, 1)
alpha = canvas[..., 3]
straight = np.clip(canvas[..., :3] * 255.0 / np.maximum(alpha, 1)[..., None], 0, 255)
Image.fromarray(np.dstack([straight, alpha]).round().astype(np.uint8), "RGBA").save(FOLDER / "12-ordu-uzak.png")
