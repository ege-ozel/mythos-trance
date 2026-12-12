"""Umay'ın iki yanındaki düş kapanlarının ışık katmanını çıkarır.

Kapanlar ağaç katmanının içinde sönük duruyordu. İplerin, halkanın ve tüylerin parlak bir kopyası
(çevresinde yumuşak ışıkla) siyah zemine yazılır; sahnede `screen` ile ağaçları izler, sesle parlar.
Çalıştır: python visualizer/notlar/umay_kapan_isik.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "umay"
# Per catcher, in the tree layer's pixels: hoop centre and radius, hanging cords, feather strips.
CATCHERS = ((256, 460, 47, (237, 274), (218, 256, 292)),
            (1392, 460, 45, (1374, 1409), (1357, 1391, 1425)))
TOP, CORD_END, TASSEL_END = 262, 560, 690
COLOUR = np.array([255, 222, 205], "f4")  # BGR, icy blue-white


def main():
    art = cv2.imread(str(DIR / "05-agaclar.png")).astype("f4")
    blue, green, red = art[..., 0], art[..., 1], art[..., 2]
    painted = np.clip(1 - (green - np.maximum(red, blue) - 20) / 60, 0, 1)  # not the green ground
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    mask = np.zeros(art.shape[:2], np.uint8)
    halo = np.zeros(art.shape[:2], "f4")
    for cx, cy, radius, cords, feathers in CATCHERS:
        cv2.circle(mask, (cx, cy), radius + 4, 1, -1)
        cv2.rectangle(mask, (cx - 8, TOP), (cx + 8, cy - radius), 1, -1)
        for cord in cords:
            cv2.rectangle(mask, (cord - 4, cy + radius - 8), (cord + 4, CORD_END), 1, -1)
        for feather in feathers:
            cv2.rectangle(mask, (feather - 9, cy + radius - 12), (feather + 9, TASSEL_END), 1, -1)
        halo += np.exp(-(np.hypot(x - cx, y - cy) / (radius * 1.15)) ** 4)
    strands = painted * mask
    shade = (art.mean(axis=2) / 255) ** 1.5  # keeps the painted bevels: a flat copy turns into a white blot
    light = (0.7 * strands * (0.15 + shade) + 0.2 * cv2.GaussianBlur(strands, (0, 0), 3)  # the web still shows
             + 0.6 * cv2.GaussianBlur(strands, (0, 0), 14) + 0.08 * halo)
    cv2.imwrite(str(DIR / "10-kapan-isik.png"),
                np.clip(np.clip(light, 0, 1)[..., None] * COLOUR, 0, 255).astype(np.uint8))
    print("hazir")


if __name__ == "__main__":
    main()
