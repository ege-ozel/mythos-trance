"""Mergen'in yayı: figür katmanından kesilmiş, üstünden ışık akan ayrı katman.

Yüz ve gövde dahil değil (figürde nabız yasak); yalnız yay, el ve ok dışarıda.
Çalıştır: python visualizer/notlar/mergen_yay.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from visualizer.assets import load_layer

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "mergen"
UPPER = [(925, 0), (1000, 20), (1090, 100), (1165, 165), (1170, 232), (1100, 232), (1085, 210),
         (1068, 135), (1015, 55)]
LOWER = [(1090, 350), (1100, 420), (1078, 500), (1040, 570), (985, 630), (930, 690),
         (880, 740), (925, 760), (1010, 705), (1090, 645), (1145, 575), (1185, 500),
         (1195, 420), (1175, 350)]


def main():
    picture = load_layer(DIR / "04-mergen.png", "green")
    if picture.dtype != np.uint8:
        picture = np.clip(picture * 255, 0, 255).astype(np.uint8)
    h, w = picture.shape[:2]
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(UPPER, fill=255)
    draw.polygon(LOWER, fill=255)
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.5)), float) / 255
    out = picture.astype(float)
    out *= soft[..., None]
    Image.fromarray(out.astype(np.uint8), "RGBA").save(DIR / "08-yay.png")
    print("hazir", picture.shape, picture.dtype)


if __name__ == "__main__":
    main()
