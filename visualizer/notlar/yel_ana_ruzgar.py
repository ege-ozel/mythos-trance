"""Yel Ana'nın rüzgâr katmanındaki dört sarmalı ayrı dönebilen disklere ayırır.

Işık siyah üstünde olduğundan taban + diskler toplandığında resmin kendisi çıkar.
Sahnede diskler "add", "follow": "firtina" ve kendi merkezinde (pivot) döner.

    python visualizer/notlar/yel_ana_ruzgar.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
SPIRALS = [(915, 168, 128), (1098, 189, 95), (1046, 338, 120), (546, 525, 160)]  # x, y, yarıçap
INSIDE, OUTSIDE = 65, 15  # geçiş: yarıçapın bu kadar içinden bu kadar dışına


def main() -> None:
    art = np.asarray(Image.open(FOLDER / "02-firtina.png").convert("RGB"), np.float32)
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    rest = np.ones(art.shape[:2], np.float32)
    for number, (cx, cy, radius) in enumerate(SPIRALS, 1):
        out = np.clip((np.hypot(x - cx, y - cy) - (radius - INSIDE)) / (INSIDE + OUTSIDE), 0, 1)
        weight = 1 - out * out * (3 - 2 * out)
        weight = np.minimum(weight, rest)
        rest = rest - weight
        Image.fromarray(np.round(art * weight[..., None]).astype(np.uint8)).save(
            FOLDER / f"02-sarmal-{number}.png")
    Image.fromarray(np.round(art * rest[..., None]).astype(np.uint8)).save(FOLDER / "02-firtina-taban.png")


if __name__ == "__main__":
    main()
