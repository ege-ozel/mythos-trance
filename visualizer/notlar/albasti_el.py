"""Albastı'nın elini kapaktaki pençeli elle değiştirir.

Kapak, sahneyle aynı ölçüde (1672x941), o yüzden el olduğu yerden kesilip yumuşak kenarla
figürün üstüne konur. Avuçtaki ve altındaki kızıl büyü ayrı bir ışık katmanı olur.

    python visualizer/notlar/albasti_el.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "art" / "katmanlar" / "albasti"
cover = np.asarray(Image.open(ROOT / "art" / "kapaklar" / "12.Albastı.png").convert("RGB")).astype(np.float32)
shape = cover.shape[:2]


def points(pairs):
    """Points read on the cover enlarged four times from (570, 370)."""
    return np.array([(570 + x / 4, 370 + y / 4) for x, y in pairs], np.int32)


HAND = points([(215, 105), (265, 92), (350, 110), (440, 140), (520, 145), (600, 200), (660, 270),
               (720, 330), (768, 345), (752, 388), (776, 417), (815, 408), (860, 390), (945, 385),
               (870, 430), (790, 480), (720, 540), (620, 550), (540, 520), (470, 540), (540, 590),
               (615, 660), (520, 640), (420, 600), (350, 540), (340, 470), (358, 412), (392, 372),
               (388, 325), (385, 290), (390, 220), (320, 190), (270, 150)])

# The painting has seven fingers. The stub on the left and the upper one on the right are
# covered with the cloth and threads next to them, so five are left.
EXTRA = [
    (points([(245, 335), (285, 300), (350, 305), (386, 325), (392, 372), (356, 412), (335, 440),
             (290, 435), (250, 400)]), (-30, 4)),
    (points([(752, 328), (815, 272), (925, 248), (935, 275), (870, 320), (838, 378), (810, 408), (772, 416),
             (752, 388), (772, 345)]), (18, -30)),
]
for outline, (dx, dy) in EXTRA:
    spot = np.zeros(shape, np.uint8)
    cv2.fillPoly(spot, [outline], 255)
    spot = cv2.GaussianBlur(cv2.dilate(spot, np.ones((3, 3))).astype(np.float32) / 255, (0, 0), 1.3)[..., None]
    nearby = np.roll(cover, (-dy, -dx), axis=(0, 1))  # the pixels at (x + dx, y + dy)
    cover = cover * (1 - spot) + nearby * spot

hand = np.zeros(shape, np.uint8)
cv2.fillPoly(hand, [HAND], 255)
# Wide soft patch around the hand, so the old hand underneath is fully hidden.
patch = np.zeros(shape, np.uint8)
cv2.ellipse(patch, (705, 455), (88, 84), 0, 0, 360, 255, -1)
cv2.ellipse(patch, (652, 390), (30, 22), 0, 0, 360, 255, -1)  # old thumb tip
patch = np.maximum(patch, cv2.dilate(hand, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))))
alpha = np.maximum(cv2.GaussianBlur(patch.astype(np.float32), (0, 0), 9),
                   cv2.GaussianBlur(cv2.dilate(hand, np.ones((5, 5))).astype(np.float32), (0, 0), 1.2))
Image.fromarray(np.dstack([cover, alpha]).clip(0, 255).astype(np.uint8), "RGBA").save(FOLDER / "09-el-kapak.png")

# Magic: the glowing threads under the hand and the light in the palm.
red = cover[..., 0]
threads = np.clip((red - cv2.GaussianBlur(red, (0, 0), 6) - 12) / 70, 0, 1) + np.clip((red - 150) / 90, 0, 1)
area = np.zeros(shape, np.float32)
cv2.ellipse(area, (715, 520), (95, 105), 25, 0, 360, 1.0, -1)
area = cv2.GaussianBlur(area, (0, 0), 18)
outside = 1 - cv2.GaussianBlur(hand.astype(np.float32) / 255, (0, 0), 2)
threads = np.clip(threads, 0, 1) * area * outside
palm = np.zeros(shape, np.float32)
cv2.ellipse(palm, (716, 468), (24, 15), 30, 0, 360, 1.0, -1)
palm = cv2.GaussianBlur(palm, (0, 0), 9) * np.clip((red - 90) / 120, 0, 1)
magic = (threads[..., None] * np.array([255.0, 55, 30])
         + cv2.GaussianBlur(threads, (0, 0), 5)[..., None] * np.array([255.0, 15, 5]) * 1.2
         + palm[..., None] * np.array([190.0, 70, 40]))
Image.fromarray(magic.clip(0, 255).astype(np.uint8)).save(FOLDER / "09-el-buyu.png")

# The face came out chalk white on loud parts: the picture itself is dimmed there.
figure = np.asarray(Image.open(FOLDER / "06-albasti.png").convert("RGB")).astype(np.float32)
face = np.zeros(shape, np.float32)
cv2.ellipse(face, (849, 175), (50, 72), 0, 0, 360, 1.0, -1)
face = cv2.GaussianBlur(face, (0, 0), 14)
pale = np.clip((figure @ np.array([0.3, 0.55, 0.15], np.float32) - 40) / 120, 0, 1)
dim = (face * pale)[..., None]
figure = figure * (1 - dim * (1 - np.array([0.74, 0.62, 0.6], np.float32)))
Image.fromarray(figure.clip(0, 255).astype(np.uint8)).save(FOLDER / "06-albasti-yuz.png")

# The real cause: the sign-light layer lights the whole forehead and nose.
signs = np.asarray(Image.open(FOLDER / "10-isaretler.png").convert("RGB")).astype(np.float32)
signs *= (1 - 0.8 * face)[..., None]
Image.fromarray(signs.clip(0, 255).astype(np.uint8)).save(FOLDER / "10-isaretler-sakin.png")
