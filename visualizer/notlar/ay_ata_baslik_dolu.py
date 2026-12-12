"""Ay Ata'nın alttaki adını doldurur: harflerin içi dantel gibi boştu, arkadaki taht görünüyordu.

Harf içindeki küçük delikler koyu gümüş-laciverte boyanıp kapatılır; "A"nın üçgen boşlukları
(büyük delikler) açık kalır. Çalıştır: python visualizer/notlar/ay_ata_baslik_dolu.py
"""
from pathlib import Path

import cv2
import numpy as np

from visualizer.assets import load_layer

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ay-ata"
COUNTER = 1000  # holes this large or larger are the openings of the letters, not lace
FILL = np.array([78, 52, 36], "f4")  # BGR, dark silver-navy


def filled(art, fill=FILL):
    """The lettering (RGBA) with its lace closed by dark silver, as BGRA."""
    alpha = art[..., 3].astype("f4") / 255
    solid = cv2.morphologyEx((alpha > 0.43).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(1 - solid, connectivity=4)
    small = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] < COUNTER]
    inside = (solid > 0) | np.isin(labels, small)
    inside = cv2.GaussianBlur(cv2.erode(inside.astype("f4"), np.ones((3, 3))), (0, 0), 0.8)[..., None]
    paint = art[..., 2::-1].astype("f4")
    # Under the painted alpha lies the dark silver, so the letter is opaque and its edges stay as painted.
    colour = paint * alpha[..., None] + np.array(fill, "f4") * (1 - alpha[..., None])
    shown = np.where(inside > 0.001, colour, paint)
    out = np.dstack([shown, np.maximum(alpha, inside[..., 0]) * 255])
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    cv2.imwrite(str(DIR / "06-baslik-dolu.png"), filled(load_layer(DIR / "06-baslik.png", "black")))
    print("hazir")


if __name__ == "__main__":
    main()
