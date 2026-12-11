"""Kızagan'ın baltasının ışığını baltanın kendi resminden çıkarır.

İki katman: kesici ağızlar (kenar) ve ağızların üstündeki oymalar (işaret). Işık resimle
birebir oturur, sapın üstüne taşmaz ve metal koyu kalır.

    python visualizer/notlar/kizagan_balta.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kizagan"

# Points read on an enlarged cut-out of the painting: box (958, 236)-(1320, 620) shown at 700x740.
def points(pairs):
    return np.array([(958 + x * 362 / 700, 236 + y * 384 / 740) for x, y in pairs], np.int32)


BLADES = [
    points([(142, 128), (185, 75), (240, 36), (320, 24), (390, 42), (442, 78), (388, 92), (362, 135),
            (364, 190), (378, 218), (338, 232), (305, 255), (276, 235), (262, 210), (212, 188), (200, 142)]),
    points([(405, 325), (432, 372), (470, 398), (540, 386), (622, 320), (600, 425), (548, 520),
            (470, 592), (370, 634), (270, 638), (170, 608), (78, 546), (160, 532), (215, 484),
            (262, 478), (300, 425), (322, 385), (362, 335)]),
]
EDGES = [
    points([(142, 128), (170, 90), (210, 55), (260, 32), (320, 25), (385, 40), (442, 78)]),
    points([(80, 547), (130, 580), (200, 615), (275, 634), (360, 630), (430, 605), (500, 560),
            (555, 505), (595, 435), (622, 322)]),
]

rgb = np.asarray(Image.open(FOLDER / "05-kizagan.png").convert("RGB")).astype(np.float32)
light = rgb @ np.array([0.5, 0.35, 0.15], np.float32)
green = (rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])) > 80
shape = light.shape

blade = np.zeros(shape, np.uint8)
cv2.fillPoly(blade, BLADES, 255)
blade = cv2.GaussianBlur(blade.astype(np.float32) / 255, (0, 0), 1.5) * ~green

band = np.zeros(shape, np.uint8)
cv2.polylines(band, EDGES, False, 255, 11, cv2.LINE_AA)
band = cv2.GaussianBlur(band.astype(np.float32) / 255, (0, 0), 2.0) * ~green

line = np.zeros(shape, np.uint8)
cv2.polylines(line, EDGES, False, 255, 2, cv2.LINE_AA)
line = cv2.GaussianBlur(line.astype(np.float32) / 255, (0, 0), 0.8)

bright = band * np.clip((light - 70) / 90, 0, 1)
core = np.maximum(bright, line * 0.45)
edge = (core[..., None] * np.array([255.0, 150, 100])
        + cv2.GaussianBlur(core, (0, 0), 5)[..., None] * np.array([255.0, 30, 8]) * 1.3)

# Engravings: thin lines that are lighter than the metal round them.
fine = light - cv2.GaussianBlur(light, (0, 0), 3.5)
carved = np.clip((fine - 7) / 28, 0, 1) * blade * (1 - np.clip(band * 1.5, 0, 1))
signs = (carved[..., None] * np.array([255.0, 105, 55])
         + cv2.GaussianBlur(carved, (0, 0), 3)[..., None] * np.array([255.0, 20, 5]) * 1.1)

for name, picture in (("08-balta-kenar.png", edge), ("08-balta-isaret.png", signs)):
    Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8)).save(FOLDER / name)
