"""Dionysos'un hareketli parçalarının katmanları: şelale, şarap, asa ve damla tuvali.

Her biri alttaki katmanın birebir kesiği: efekt sıfırken görüntü değişmez.
Çalıştır: python visualizer/notlar/dionysos_hareket.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "dionysos"

WATER = [(1411, 276), (1437, 275), (1435, 312), (1440, 348), (1388, 354), (1398, 330),
         (1402, 315), (1410, 295)]
WINE = [(1095, 90), (1295, 90), (1295, 215), (1230, 232), (1150, 238), (1095, 235)]
STAFF = [(443, 12), (527, 12), (527, 138), (497, 165), (502, 330), (482, 600), (458, 780),
         (432, 941), (378, 941), (398, 780), (418, 600), (443, 330), (453, 160), (443, 135)]


def area(size, polygon, soft):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def cut(source, polygon, soft, keep=None):
    picture = np.asarray(Image.open(DIR / source).convert("RGBA"), float)
    alpha = area((picture.shape[1], picture.shape[0]), polygon, soft)
    if keep is not None:
        alpha *= keep(picture[..., 0], picture[..., 1], picture[..., 2])
    picture[..., 3] *= alpha
    return Image.fromarray(picture.astype(np.uint8), "RGBA")


def ramp(value, low, high):
    return np.clip((value - low) / (high - low), 0, 1)


cut("02-manzara.png", WATER, 2.0,
    lambda r, g, b: ramp(b, 110, 175) * ramp(b - r, -35, -5)).save(DIR / "08-selale.png")
cut("07-asa-kadeh.png", WINE, 1.5,
    lambda r, g, b: ramp(b - g, -8, 8)).save(DIR / "08-sarap.png")
cut("07-asa-kadeh.png", STAFF, 1.5).save(DIR / "08-asa-isik.png")
Image.new("RGBA", (1672, 941), (0, 0, 0, 0)).save(DIR / "08-damlalar.png")
print("hazır")
