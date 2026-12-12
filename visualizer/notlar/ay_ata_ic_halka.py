"""Ay Ata'nın halka katmanından en içteki ince çemberi siler (kullanıcı isteği, 2026-12-12).

Çember ayın ağzının önünden geçen bir çizgi gibi görünüyordu; diğer halkalar olduğu gibi kalır.
Çalıştır: python visualizer/notlar/ay_ata_ic_halka.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ay-ata"
CENTRE, RADIUS = (840, 384), 274  # fitted to the line in 02-halkalar.png
INSIDE, OUTSIDE, SOFT = 9, 6, 2.0  # pixels cleared inside and outside the line, and the soft edge


def main():
    art = cv2.imread(str(DIR / "02-halkalar.png")).astype("f4")
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]].astype("f4")
    off = np.hypot(x - CENTRE[0], y - CENTRE[1]) - RADIUS
    keep = np.clip(np.maximum(-INSIDE - off, off - OUTSIDE) / SOFT, 0, 1)
    cv2.imwrite(str(DIR / "02-halkalar-icsiz.png"), np.clip(art * keep[..., None], 0, 255).astype(np.uint8))
    print("hazir")


if __name__ == "__main__":
    main()
