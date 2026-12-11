"""Albastı'nın elini kapaktaki pençeli elin düzeltilmiş haliyle değiştirir.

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


# The cover's hand has seven fingers, so GPT redrew it on a square cut of the cover
# (550, 300)-(870, 620); kaynak/el-gpt.png goes back into the same place.
redrawn = Image.open(FOLDER / "kaynak" / "el-gpt.png").convert("RGB").resize((320, 320), Image.LANCZOS)
cover = cover.copy()
cover[300:620, 550:870] = np.asarray(redrawn).astype(np.float32)


def points(pairs):
    """Points read on the redrawn square shown at 640x640."""
    return np.array([(550 + x / 2, 300 + y / 2) for x, y in pairs], np.int32)


HAND = points([(142, 198), (192, 190), (255, 218), (305, 225), (380, 268), (420, 330), (440, 350),
               (500, 332), (478, 358), (432, 385), (385, 392), (390, 410), (335, 425), (362, 462),
               (310, 448), (265, 432), (215, 412), (216, 452), (192, 420), (186, 385), (195, 350),
               (230, 295), (238, 252), (182, 230)])

hand = np.zeros(shape, np.uint8)
cv2.fillPoly(hand, [HAND], 255)
# Wide soft patch around the hand, so the old hand underneath is fully hidden.
patch = np.zeros(shape, np.uint8)
cv2.ellipse(patch, (708, 455), (104, 92), 0, 0, 360, 255, -1)
cv2.ellipse(patch, (645, 395), (34, 26), 0, 0, 360, 255, -1)  # old thumb tip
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
cv2.ellipse(palm, (708, 460), (24, 15), 30, 0, 360, 1.0, -1)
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
