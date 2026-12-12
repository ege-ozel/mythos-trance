"""Umay'ın hale halkasındaki tepe yıldızının sabit kopyasını çıkarır.

Halka döndüğünde yıldız tacın üstünden kayıp gidiyordu (taç sivrisi "kesik" kalıyordu).
Sabit bir kopyası taçta kalır (kendi katmanı); halkadaki yıldız halkayla dönmeye devam eder.
Çalıştır: python visualizer/notlar/umay_hale_yildiz.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "umay"
CENTRE = (836, 385)
STAR = (836, 112)


def star_mask(shape):
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype("f4")
    dx, dy = x - STAR[0], y - STAR[1]
    core = np.exp(-(np.hypot(dx, dy) / 30) ** 4)
    tall = np.exp(-(dx / 7) ** 2) * np.exp(-(np.abs(dy) / 90) ** 6)
    wide = np.exp(-(dy / 6) ** 2) * np.exp(-(np.abs(dx) / 55) ** 6)
    return np.clip(core + tall + wide, 0, 1)


def main():
    art = cv2.imread(str(DIR / "02-hale.png")).astype("f4")
    mask = star_mask(art.shape[:2])
    cv2.imwrite(str(DIR / "02-hale-yildiz.png"), np.clip(art * mask[..., None], 0, 255).astype(np.uint8))
    print("hazir")


if __name__ == "__main__":
    main()
