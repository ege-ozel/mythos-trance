"""Asena'nın sırtındaki düz gri-mavi alanı siler.

Kaynakta tüylerle yeşil zemin arasında düz renk bir şerit boyalıydı; videoda gri bir bant gibi
duruyordu. O renk yeşile çevrilir, sonra kenardaki teller kendi rengiyle anahtarlanır.

    python visualizer/notlar/asena_sirt.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from visualizer.assets import load_layer  # noqa: E402

FOLDER = ROOT / "art" / "katmanlar" / "asena"
BAND = np.array([138.0, 186.0, 250.0])  # şeridin düz rengi
SCREEN = np.array([2.0, 249.0, 5.0])

rgb = np.asarray(Image.open(FOLDER / "06-asena.png").convert("RGB")).astype(np.float32)
green = (rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])) > 150
screen = np.median(rgb[green], axis=0)
reach = cv2.distanceTransform((~green).astype(np.uint8), cv2.DIST_L2, 5)
# Pure band colour, and its blend with the green, near the outline only.
mix = screen - BAND
share = np.clip(((rgb - BAND) @ mix) / (mix @ mix), 0, 1)
off = np.linalg.norm(rgb - (BAND + share[..., None] * mix), axis=2)
plain = np.clip((52 - off) / 22, 0, 1) * (reach < 34)
# A few flat cyan squares sit on the same outline.
square = (np.linalg.norm(rgb - np.array([85.0, 220.0, 252.0]), axis=2) < 55) & (reach < 34)
square = cv2.dilate(square.astype(np.uint8), np.ones((3, 3))).astype(bool)
plain = np.where(square, 1.0, plain).astype(np.float32)
cleared = rgb * (1 - plain[..., None]) + screen * plain[..., None]

temp = FOLDER / "_sirt-ara.png"
Image.fromarray(cleared.round().astype(np.uint8)).save(temp)
keyed = load_layer(temp, "green").astype(np.float32)
temp.unlink()
alpha = keyed[..., 3] / 255.0

# Where the band was, soft dark fur fades out from the body instead of a flat field.
solid = ((alpha > 0.9) & (plain < 0.4)).astype(np.uint8)
count, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
body = (labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype(np.float32)
core = cv2.erode(body, np.ones((7, 7)))
weight = cv2.GaussianBlur(core, (0, 0), 9)
fur = cv2.GaussianBlur(rgb * core[..., None], (0, 0), 9) / np.maximum(weight, 1e-4)[..., None]
grain = (rgb - cv2.GaussianBlur(rgb, (0, 0), 2))
fur = np.clip(fur + np.roll(grain, (14, 9), axis=(0, 1)) * 0.8, 0, 255)
away = cv2.distanceTransform((body < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
soft = np.clip(1.0 - away / 13.0, 0, 1) * cv2.GaussianBlur(plain.astype(np.float32), (0, 0), 1.0)

own = np.clip(cleared - (1.0 - alpha)[..., None] * screen, 0, 255)  # premultiplied
own[..., 1] = np.minimum(own[..., 1], 0.8 * own[..., 2] + 0.2 * own[..., 0])
own[..., 0] = np.minimum(own[..., 0], own[..., 1] + 6)  # otherwise the strands turn purple
thin = (cv2.erode(alpha, np.ones((5, 5))) < 0.99).astype(np.float32)
colour = keyed[..., :3] * (1 - thin[..., None]) + own * thin[..., None]

under = soft * (1.0 - alpha)
colour = colour + fur * under[..., None]
alpha = alpha + under

# The seam between band and fur keyed to a bright blue line; give it the fur's colour.
near = cv2.dilate((plain > 0.5).astype(np.uint8), np.ones((7, 7))).astype(np.float32)
shown = colour / np.maximum(alpha, 1 / 255)[..., None]
vivid = np.clip((shown[..., 2] - shown[..., 0] - 70) / 50, 0, 1) * np.clip((190 - shown[..., 1]) / 40, 0, 1)
seam = (near * vivid)[..., None]
colour = colour * (1 - seam) + fur * alpha[..., None] * seam

# White tips left floating outside the outline are dropped.
count, labels, stats, _ = cv2.connectedComponentsWithStats((alpha > 0.3).astype(np.uint8))
attached = cv2.dilate((labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype(np.uint8), np.ones((3, 3)))
loose = (labels > 0) & (attached == 0) & (reach < 40)
loose = cv2.dilate(loose.astype(np.uint8), np.ones((3, 3))).astype(bool) & (attached == 0)
alpha = np.where(loose, 0.0, alpha)
colour = np.where(loose[..., None], 0.0, colour)

# White chips along the outline take the fur's colour too.
depth = cv2.distanceTransform((alpha > 0.3).astype(np.uint8), cv2.DIST_L2, 5)
shown = colour / np.maximum(alpha, 1 / 255)[..., None]
white = np.clip((shown[..., 0] - 140) / 60, 0, 1) * np.clip((13 - depth) / 5, 0, 1) * (reach < 40)
pale = np.clip(fur * 1.25 + 10, 0, 255) * alpha[..., None]
colour = colour * (1 - white[..., None]) + pale * white[..., None]

straight = np.clip(colour / np.maximum(alpha, 1 / 255)[..., None], 0, 255)
Image.fromarray(np.dstack([straight, alpha * 255]).round().astype(np.uint8), "RGBA").save(FOLDER / "06-asena-temiz.png")
