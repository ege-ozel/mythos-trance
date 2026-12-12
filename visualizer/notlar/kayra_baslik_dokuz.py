"""Kayra Han'ın adı ve ağaçtaki "9" madalyonları.

Ad kapaktan büyük ve içi boştu (arkadaki altın tahta karışıyordu): kapaktaki boya ölçeklenir, içi koyu
bronzla doldurulur. Dönen çizim sembollerinin yerine kapaktaki altı "9" madalyonu gelir; `12-dokuz-isik`
aynı madalyonların yalnız ışığıdır (sesle parlar).
Çalıştır: python visualizer/notlar/kayra_baslik_dokuz.py
"""
from pathlib import Path

import cv2
import numpy as np

from visualizer.assets import load_layer
from visualizer.notlar.ay_ata_baslik_dolu import filled
from visualizer.notlar.yel_ana_baslik import placed

ROOT = Path(__file__).resolve().parents[2] / "art"
DIR = ROOT / "katmanlar" / "kayra-han"
BRONZE = (22, 38, 62)  # BGR
# x, y, radius on the cover (1672x941)
NINES = ((367, 147, 36), (585, 289, 32), (470, 404, 34), (1353, 156, 37), (1081, 289, 32), (1196, 408, 34))


def main():
    art = filled(load_layer(DIR / "09-baslik.png", "black"), BRONZE)
    cv2.imwrite(str(DIR / "09-baslik-dolu.png"), placed(art, 1015, 730, ((278, 950), (1065, 1443))))
    cover = cv2.imdecode(np.fromfile(ROOT / "kapaklar" / "2.Kayra Han.png", np.uint8), cv2.IMREAD_COLOR)
    cover = cv2.resize(cover, (1672, 941), interpolation=cv2.INTER_LANCZOS4)
    y, x = np.mgrid[0:941, 0:1672]
    mask = np.zeros((941, 1672), "f4")
    for cx, cy, radius in NINES:
        mask = np.maximum(mask, np.clip((radius + 4 - np.hypot(x - cx, y - cy)) / 9, 0, 1))
    cv2.imwrite(str(DIR / "12-dokuz.png"), np.dstack([cover, (mask * 255).astype(np.uint8)]))
    bright = np.clip((cover.mean(axis=2) - 90) / 110, 0, 1)
    light = cover.astype("f4") * (bright * mask)[..., None]
    light = 0.5 * light + cv2.GaussianBlur(light, (0, 0), 5) + cv2.GaussianBlur(light, (0, 0), 14)
    cv2.imwrite(str(DIR / "12-dokuz-isik.png"), np.clip(light, 0, 255).astype(np.uint8))
    print("hazir")


if __name__ == "__main__":
    main()
