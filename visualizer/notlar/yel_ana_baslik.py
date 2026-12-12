"""Yel Ana'nın adını kapaktaki boy ve aralıkla, içi dolu olarak hazırlar.

Eski hâli kapaktan büyüktü, iki sözcük birbirine yapışıyordu ve harflerin içinden elbise görünüyordu.
Her sözcük kapaktaki yerine ölçeklenir; çıktı tuval boyundadır (sahnede scale 1).
Çalıştır: python visualizer/notlar/yel_ana_baslik.py
"""
from pathlib import Path

import cv2
import numpy as np

from visualizer.assets import load_layer
from visualizer.notlar.ay_ata_baslik_dolu import filled

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
SPLIT = 815  # between the words, in 06-baslik.png
TOP = 711  # where the letters start on the cover
WORDS = ((410, 770), (862, 1255))  # left and right edge of YEL and ANA on the cover


def placed(art, split, top, words):
    """Each word of `art` scaled to sit between its two edges on a canvas-sized layer, its top at `top`."""
    out = np.zeros((941, 1672, 4), np.uint8)
    rows = np.nonzero((art[..., 3] > 110).any(1))[0]
    for half, (left, right) in zip(((0, split), (split, art.shape[1])), words):
        part = art[:, half[0]:half[1]]
        columns = np.nonzero((part[..., 3] > 110).any(0))[0]
        pad = 12
        cut = part[rows[0] - pad:rows[-1] + pad + 1, columns[0] - pad:columns[-1] + pad + 1]
        scale = (right - left) / (columns[-1] - columns[0])
        small = cv2.resize(cut, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        x, y = int(round(left - pad * scale)), int(round(top - pad * scale))
        out[y:y + small.shape[0], x:x + small.shape[1]] = small
    return out


def main():
    art = filled(load_layer(DIR / "06-baslik.png", "black"))
    cv2.imwrite(str(DIR / "06-baslik-dolu.png"), placed(art, SPLIT, TOP, WORDS))
    print("hazir")


if __name__ == "__main__":
    main()
