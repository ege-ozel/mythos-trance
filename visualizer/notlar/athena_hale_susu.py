"""Athena'nın halesinin önünde sabit duran defne yaprakları.

Kenarlar dört kat büyütülmüş maskede yumuşatılır; yaprakların içi doludur, arkadaki meander
halkası dönerken üstlerinden görünmez. Tepelikler ve tepedeki ince çember çizgisi alınmaz.

    python visualizer/notlar/athena_hale_susu.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "athena"
art = np.asarray(Image.open(FOLDER / "04-hale-celenk.png").convert("RGB")).astype(np.float32)
height, width = art.shape[:2]

big = cv2.resize(art.max(axis=2), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
mask = (cv2.GaussianBlur(big, (0, 0), 3) > 62).astype(np.uint8)
# only specks and hair-thin edges go; the stem between the leaves stays
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
mask = (cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 5) > 0.5).astype(np.uint8)
count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
mask = np.isin(labels, np.flatnonzero(stats[:, cv2.CC_STAT_AREA] > 2000)[1:]).astype(np.float32)
alpha = cv2.resize(mask, (width, height), interpolation=cv2.INTER_AREA)
alpha[:215, 666:1004] = 0  # what is left of the circle line over the top

Image.fromarray(np.dstack([art, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(
    FOLDER / "04-hale-susu.png")
