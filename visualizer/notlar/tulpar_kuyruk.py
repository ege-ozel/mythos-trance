"""Tulpar'ın yele ve kuyruk tellerindeki kare lekeleri ve yeşil kalıntıyı temizler.

Yeşil anahtar, ince tellerin rengini yakındaki dolu bölgeden ödünç alıyor; yele ve kuyrukta bu
kare lekelere dönüşüyordu. İnce tellerde renk telin kendi pikselinden alınır. Sonra bütün atta
yeşil, kırmızı ile mavinin ortasını geçemez: kapakta turkuaz yok.

    python visualizer/notlar/tulpar_kuyruk.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from visualizer.assets import load_layer  # noqa: E402

FOLDER = ROOT / "art" / "katmanlar" / "tulpar"

keyed = load_layer(FOLDER / "05-tulpar.png", "green").astype(np.float32)
rgb = np.asarray(Image.open(FOLDER / "05-tulpar.png").convert("RGB")).astype(np.float32)
alpha = keyed[..., 3] / 255.0

excess = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
screen = np.median(rgb[excess > 150], axis=0)
own = np.clip(rgb - (1.0 - alpha)[..., None] * screen, 0, 255)  # premultiplied
own[..., 1] = np.minimum(own[..., 1], 0.8 * own[..., 2] + 0.2 * own[..., 0])
own[..., 0] = np.minimum(own[..., 0], own[..., 1])  # otherwise the strands turn purple

# Only the thin, partly see-through strands; the solid body stays as it was.
thin = cv2.GaussianBlur((cv2.erode(alpha, np.ones((5, 5))) < 0.99).astype(np.float32), (0, 0), 1.5)
colour = keyed[..., :3] * (1 - thin[..., None]) + own * thin[..., None]
# No teal anywhere: green stays at or below halfway between red and blue.
colour[..., 1] = np.minimum(colour[..., 1], 0.5 * (colour[..., 0] + colour[..., 2]))

straight = np.clip(colour / np.maximum(alpha, 1 / 255)[..., None], 0, 255)
Image.fromarray(np.dstack([straight, alpha * 255]).round().astype(np.uint8), "RGBA").save(FOLDER / "05-tulpar-temiz.png")
