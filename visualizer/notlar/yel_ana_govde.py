"""Yel Ana'nın gövdesini opak yapar: arkadaki gök ve sarmallar elbisenin içinden görünmesin.

Siyah zeminli resimde koyu kumaş yarı saydam kalıyordu. Gövde, kollar ve etek içinde alfa tama
çekilir; saç uçları ve dış tüller olduğu gibi kalır. Siyah üstünde görüntü değişmez.

    python visualizer/notlar/yel_ana_govde.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
BODY = [(840, 92), (878, 118), (895, 155), (892, 182), (868, 190), (868, 215), (897, 242), (925, 268),
        (945, 325), (990, 378), (1062, 398), (1095, 392), (1137, 408), (1125, 422), (1062, 424), (1005, 432),
        (975, 458), (988, 525), (1008, 595), (1022, 690), (1045, 742), (1105, 835), (1190, 905), (1150, 925),
        (900, 930), (650, 920), (465, 890), (400, 850), (485, 805), (600, 765), (655, 680), (645, 600),
        (705, 522), (792, 455), (800, 425), (740, 430), (645, 432), (570, 420), (568, 400), (645, 398),
        (700, 385), (742, 312), (762, 262), (790, 235), (820, 212), (815, 170), (760, 200), (690, 215),
        (650, 195), (720, 145), (800, 100)]

rgb = np.asarray(Image.open(FOLDER / "05-yelana.png").convert("RGB")).astype(np.float32)
light = np.clip((rgb - 8.0) * 255.0 / 247.0, 0, 255)  # motorun siyah anahtarıyla aynı
alpha = light.max(axis=2)

painted = (alpha > 6).astype(np.uint8)
painted = cv2.morphologyEx(painted, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
painted = ndimage.binary_fill_holes(painted).astype(np.float32)
inside = np.zeros(alpha.shape, np.uint8)
cv2.fillPoly(inside, [np.array(BODY, np.int32)], 1)
# Ellerde yalnız ten opak olur: yoksa parmak araları siyah leke olur.
skin = ((rgb[..., 0] > rgb[..., 2] + 8) & (alpha > 14)).astype(np.uint8)
skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((3, 3))).astype(np.float32)
for left, right in ((555, 648), (1062, 1145)):
    painted[370:450, left:right] = skin[370:450, left:right]
solid = cv2.GaussianBlur(cv2.erode(painted * inside, np.ones((3, 3))), (0, 0), 1.5)

full = np.maximum(alpha, solid * 255.0)
straight = np.clip(light * 255.0 / np.maximum(full, 1.0)[..., None], 0, 255)
Image.fromarray(np.dstack([straight, full]).round().astype(np.uint8), "RGBA").save(FOLDER / "05-yelana-dolu.png")
