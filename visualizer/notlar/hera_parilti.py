"""Hera'nın kemer ve taht ışığını kısar; yüksek seste neon sarısına dönüyordu.

    python visualizer/notlar/hera_parilti.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "hera"
light = np.asarray(Image.open(FOLDER / "07-parilti.png").convert("RGB")).astype(np.float32)
height = light.shape[0]
rows = np.arange(height, dtype=np.float32)[:, None, None] / height
# full strength on the jewels above, about half from the belt down
light *= 1.0 - 0.5 * np.clip((rows - 0.60) / 0.07, 0, 1)
Image.fromarray(light.clip(0, 255).astype(np.uint8)).save(FOLDER / "07-parilti-sakin.png")
