"""Athena'nın halesinin önünde sabit duran çerçeve: defne yaprakları ve iki tepelik.

İçleri dolu (saydam değil), arkadaki meander halkası dönerken üstlerinden görünmez.

    python visualizer/notlar/athena_hale_susu.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "athena"
wreath = np.asarray(Image.open(FOLDER / "04-hale-celenk.png").convert("RGB")).astype(np.float32)
crests = np.asarray(Image.open(FOLDER / "04-hale-amblem.png").convert("RGB")).astype(np.float32)
art = np.maximum(wreath, crests)

solid = (art.max(axis=2) > 38).astype(np.uint8)
solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
alpha = np.maximum(cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 0.8),
                   np.clip(art.max(axis=2) / 90, 0, 1) * (1 - solid))
straight = np.where(solid[..., None] > 0, art, art / np.maximum(alpha, 1 / 255)[..., None])
Image.fromarray(np.dstack([straight, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(
    FOLDER / "04-hale-susu.png")
