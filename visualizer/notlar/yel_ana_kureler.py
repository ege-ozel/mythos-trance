"""Yel Ana'nın takımyıldız kürelerini şimşek resminden ayırır; sahnede her biri kendi merkezinde döner.

Çalıştır: python visualizer/notlar/yel_ana_kureler.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
# x, y, radius of each round orb in 03-simsek.png. The clusters that hang on the lightning stay with it.
ORBS = ((938, 186, 32), (1115, 178, 54), (1054, 340, 39), (1092, 566, 41), (1562, 271, 33), (1486, 601, 32),
        (354, 386, 43), (415, 449, 33), (132, 549, 40))
SOFT = 5  # pixels over which the cut fades


def main():
    art = cv2.imread(str(DIR / "03-simsek.png"), cv2.IMREAD_UNCHANGED).astype("f4")
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    rest = np.ones(art.shape[:2], "f4")
    for number, (cx, cy, radius) in enumerate(ORBS, 1):
        weight = np.minimum(np.clip((radius - np.hypot(x - cx, y - cy)) / SOFT, 0, 1), rest)
        rest = rest - weight
        cv2.imwrite(str(DIR / f"03-kure-{number}.png"), np.round(art * weight[..., None]).astype(np.uint8))
    cv2.imwrite(str(DIR / "03-simsek-kuresiz.png"), np.round(art * rest[..., None]).astype(np.uint8))
    print("hazir", art.shape)


if __name__ == "__main__":
    main()
