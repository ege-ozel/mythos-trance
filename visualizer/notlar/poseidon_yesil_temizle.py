"""Poseidon: paint over the green-screen leftovers (small green blobs) along the edges of the foam.

Reads the untouched copies in art/kaynak/poseidon/. Run from the repo root:
python visualizer/notlar/poseidon_yesil_temizle.py
"""
from pathlib import Path
import shutil
import cv2, numpy as np
from visualizer.assets import load_layer

LAYERS, BACKUP = Path("art/katmanlar/poseidon"), Path("art/kaynak/poseidon")
BACKUP.mkdir(parents=True, exist_ok=True)
for name in ("02-dalga.png", "19-kopuk-atlar.png"):
    old = BACKUP / name.replace(".png", "-yesil-onceki.png")
    if not old.exists():
        shutil.copy(LAYERS / name, old)
    raw = cv2.imread(str(old), cv2.IMREAD_UNCHANGED)
    alpha = load_layer(old, "green")[..., 3]
    near_edge = cv2.distanceTransform((alpha > 25).astype(np.uint8), cv2.DIST_L2, 5) < 30
    b, g, r = [raw[..., i].astype(int) for i in range(3)]
    green = (g > r + 40) & (g > b + 15) & (alpha > 25) & near_edge
    mask = cv2.dilate(green.astype(np.uint8), np.ones((3, 3)))
    raw[..., :3] = cv2.inpaint(raw[..., :3].copy(), mask, 4, cv2.INPAINT_TELEA)
    cv2.imwrite(str(LAYERS / name), raw)
    print(name, int(green.sum()), "green pixels painted over")
