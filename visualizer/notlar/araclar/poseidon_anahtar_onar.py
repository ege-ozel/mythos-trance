"""Poseidon yeşil perde katmanlarında, parlak camgöbeği/beyaz yerlerin yanlışlıkla şeffaf
kalmasını onarır: şeklin içinde, yeşil perde rengine yakın OLMAYAN her piksel opak olur.

Kullanım: python visualizer/notlar/araclar/poseidon_anahtar_onar.py dalga ada poseidon sutunlar
"""
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from visualizer.assets import load_layer  # noqa: E402

KLASOR = Path("art/katmanlar/poseidon")
YEDEK = Path("art/kaynak/poseidon/orijinal")
DOSYA = {"dalga": "02-dalga.png", "ada": "03-ada.png", "poseidon": "05-poseidon.png",
         "sutunlar": "06-sutunlar.png"}


def onar(ad: str) -> None:
    yol = KLASOR / DOSYA[ad]
    yedek = YEDEK / DOSYA[ad]
    if not yedek.exists():
        shutil.copy2(yol, yedek)
    kaynak = yedek
    ham = cv2.imread(str(kaynak))[..., ::-1].astype(np.float32)
    eski = load_layer(kaynak, "green").astype(np.float32)
    alfa = eski[..., 3]
    # şeklin dış sınırı (içi doldurulmuş)
    kati = (alfa > 200).astype(np.uint8)
    kont, _ = cv2.findContours(kati, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dolgu = np.zeros_like(kati)
    cv2.drawContours(dolgu, kont, -1, 1, -1)
    fazla = ham[..., 1] - np.maximum(ham[..., 0], ham[..., 2])
    perde = (fazla >= 140).astype(np.uint8)
    uzak = cv2.distanceTransform(1 - perde, cv2.DIST_L2, 3) >= 4   # kenarlar eskisi gibi kalsın
    gercek = (dolgu > 0) & (fazla < 140) & uzak
    yeni_alfa = np.where(gercek, 255.0, alfa)
    duz = eski[..., :3] / np.maximum(alfa, 1.0)[..., None] * 255.0   # eski düz renk
    if ad != "dalga":   # su camgöbeği olabilir; öbürlerinde yeşil taşma bastırılır
        ham = ham.copy()
        ham[..., 1] = np.minimum(ham[..., 1], np.maximum(ham[..., 0], ham[..., 2]))
    renk = np.where(gercek[..., None], ham, duz)
    cikti = np.dstack([np.clip(renk, 0, 255), yeni_alfa]).astype(np.uint8)
    cv2.imwrite(str(yol), cv2.cvtColor(cikti, cv2.COLOR_RGBA2BGRA))
    print(ad, "onarılan piksel:", int((gercek & (alfa < 250)).sum()))


if __name__ == "__main__":
    for ad in sys.argv[1:]:
        onar(ad)
