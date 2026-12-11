"""Asena: ayı gökten ayırır (kapaktaki gibi küçültüp indirebilmek için) ve kurdun altına kaya koyar.

Ay göğe boyalıydı; gökte yeri komşu yıldızlı gökle doldurulur, ay ayrı katman olur.
Kaya, manzaradaki tepenin kesilip pençelerin altına yükseltilmiş kopyasıdır.

    python visualizer/notlar/asena_ay_kaya.py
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
MOON, HOLE = (1119, 279), (680, 300)  # ayın merkezi; gökte onu dolduracak boş yerin merkezi
RISE = 40  # tepe bu kadar yükselir

sky = np.asarray(Image.open(FOLDER / "01-gok.png").convert("RGB")).astype(np.float32)
height, width = sky.shape[:2]
y, x = np.mgrid[0:height, 0:width].astype(np.float32)
far = np.hypot(x - MOON[0], y - MOON[1])

patch = np.roll(sky, (MOON[1] - HOLE[1], MOON[0] - HOLE[0]), axis=(0, 1))
cover = np.clip((258 - far) / 40, 0, 1)[..., None]
Image.fromarray((sky * (1 - cover) + patch * cover).round().astype(np.uint8)).save(FOLDER / "01-gok-aysiz.png")

disc = np.clip((176 - far) / 4, 0, 1)
halo = 0.7 * np.clip((222 - far) / 46, 0, 1) ** 1.5
alpha = np.maximum(disc, halo)
Image.fromarray(np.dstack([sky, alpha * 255]).round().astype(np.uint8), "RGBA").save(FOLDER / "10-ay.png")

land = load_layer(FOLDER / "04-manzara.png", "green").astype(np.float32)
ridge = [(470, 850), (545, 800), (630, 775), (720, 760), (820, 745), (940, 730), (1020, 740), (1085, 765),
         (1170, 805), (1265, 850), (1190, 925), (580, 925)]
inside = np.zeros(land.shape[:2], np.uint8)
cv2.fillPoly(inside, [np.array(ridge, np.int32)], 255)
mask = cv2.GaussianBlur(inside.astype(np.float32) / 255.0, (0, 0), 3)
rows = np.arange(land.shape[0], dtype=np.float32)[:, None]
mask *= np.clip((915 - rows) / 45, 0, 1)  # alt kenar zeminde erir
rock = np.roll(land * mask[..., None], -RISE, axis=0)
solid = rock[..., 3]
straight = np.clip(rock[..., :3] * 255.0 / np.maximum(solid, 1)[..., None], 0, 255)
Image.fromarray(np.dstack([straight, solid]).round().astype(np.uint8), "RGBA").save(FOLDER / "11-kaya.png")
