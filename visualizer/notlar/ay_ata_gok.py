"""Ay Ata gökyüzü resmindeki ikinci (sabit) ayı siler.

Ay ayrı katmanda (08-hilal.png) durduğu için gökyüzündeki kopyası üst üste biniyordu.
Yumuşak zemin çevreden, yıldızlar resmin sağ yanından alınır.

Çalıştır: python visualizer/notlar/ay_ata_gok.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ay-ata"

sky = np.asarray(Image.open(FOLDER / "01-gok.png").convert("RGB")).astype(np.float64)
y, x = np.mgrid[:sky.shape[0], :sky.shape[1]]
far = np.hypot(x - 838.0, y - 356.0)
hole = np.clip((318.0 - far) / 40.0, 0.0, 1.0)[..., None]
around = (far > 318.0).astype(float)
smooth = np.dstack([gaussian_filter(sky[..., c] * around, 130) for c in range(3)])
smooth /= np.maximum(gaussian_filter(around, 130), 1e-4)[..., None]
fine = sky - np.dstack([gaussian_filter(sky[..., c], 12) for c in range(3)])
fill = smooth + np.roll(fine, -575, axis=1)
clean = sky * (1.0 - hole) + fill * hole
Image.fromarray(clean.clip(0, 255).astype(np.uint8)).save(FOLDER / "01-gok-aysiz.png")
