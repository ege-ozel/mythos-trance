"""Alttaki ağaç madalyonu: 07-ornament'ten zengin altın daire, içi dolu koyu disk.

Kapaktan kesilen soluk kopyanın yerine geçer (sahnede titles.boxes boş).
Çalıştır: python visualizer/notlar/kuyas_madalyon.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kuyas"
CENTRE = (834.75, 881.0)
RADIUS = 50.5          # halkanın dış kenarı
BACK = (16, 7, 1)      # diskin içi
RICH = (1.0, 1.15, 1.35)  # kanal başına gama: soluk sarı yerine koyu altın

art = Image.open(FOLDER / "07-ornament.png").convert("RGB")
rgb = np.asarray(art).astype(np.float32) / 255.0
rgb = np.maximum(rgb ** np.array(RICH, np.float32) * 255.0, BACK)

y, x = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
distance = np.hypot(x - CENTRE[0], y - CENTRE[1])
alpha = np.clip((RADIUS + 3.0 - distance) / 3.0, 0.0, 1.0) * 255.0

Image.fromarray(np.dstack([rgb, alpha]).round().astype(np.uint8), "RGBA").save(
    FOLDER / "12-madalyon.png")
