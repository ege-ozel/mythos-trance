"""Umay'ın ellerindeki iki kürenin çevresinde dönen ışık izlerini çizer.

Küreler yalnız bir nokta ve soluk bir halkaydı; döndürülse görünmezdi ve beyaz kanadın önünde kayboluyordu.
Her küre için üç katman: çekirdek (koyu mavi kenarlı dolu top), girdap (yakında dönen kuyruklu ışıklar) ve yörünge (yatık elips üstünde dönen iki ışık).
Sahnede hepsi `spin` ile döner, hız müziğin sesiyle artar.
Çalıştır: python visualizer/notlar/umay_kure_isik.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "umay"
CANVAS = (941, 1672)
ORBS = {"sol": (470, 540), "sag": (1150, 605)}
TILT = 0.4  # height of the orbit over its width; the scene's spin uses the same number
COLOUR = np.array([255, 218, 195], "f4")  # BGR, icy blue-white


def comets(dx, dy, radius, heads, tail, width):
    """Bright heads on a circle with fading tails behind them, all turning clockwise."""
    r, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
    light = np.zeros_like(r)
    for head in heads:
        behind = (head - angle) % (2 * np.pi)
        trail = np.exp(-behind / tail) * np.clip((2.6 - behind) / 0.6, 0, 1)
        light += trail * np.exp(-((r - radius) / (width * (0.4 + 0.6 * trail))) ** 2)
        x, y = radius * np.cos(head), radius * np.sin(head)
        light += np.exp(-(np.hypot(dx - x, dy - y) / (width * 1.5)) ** 2)
    return light


def sphere(r):
    """A solid ball, deep blue at the rim and white at the heart: it reads on the white wings, where a
    glow of light alone disappears. BGRA with real alpha; only the soft rim outside the ball fades."""
    stops = [0, 6, 12, 19, 25, 30]
    bgr = np.stack([np.interp(r, stops, v) for v in ([255, 255, 245, 190, 140, 110], [255, 250, 205, 115, 62, 40],
                                                    [255, 235, 160, 70, 35, 22])], axis=-1)
    alpha = np.where(r < 24, 1.0, np.exp(-((r - 24) / 8) ** 2))
    return np.dstack([bgr, alpha * 255]).astype(np.uint8)


def hands():
    """1 where her skin is in the figure's painting (warm pixels), so the ball sits behind the fingers."""
    art = cv2.imread(str(DIR / "06-umay.png")).astype("f4")
    blue, green, red = art[..., 0], art[..., 1], art[..., 2]
    skin = ((red - blue > 35) & (red > green) & (red > 90)).astype(np.uint8)
    skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((5, 5)))
    return cv2.GaussianBlur(skin.astype("f4"), (0, 0), 0.8)


def main():
    y, x = np.mgrid[0:CANVAS[0], 0:CANVAS[1]].astype("f4")
    front = hands()
    for name, (cx, cy) in ORBS.items():
        dx, dy = x - cx, y - cy
        core = sphere(np.hypot(dx, dy))
        core[..., 3] = (core[..., 3] * (1 - front)).astype(np.uint8)
        cv2.imwrite(str(DIR / f"09-kure-{name}-cekirdek.png"), core)
        swirl = comets(dx, dy, 27, (0.0, 2.1, 4.2), 1.0, 3.2) + 0.7 * comets(dx, dy, 40, (1.0, 4.1), 0.8, 2.2)
        orbit = comets(dx, dy / TILT, 58, (0.5, 3.6), 1.1, 4.5)  # drawn already lying flat
        for layer, light in (("girdap", swirl), ("yorunge", orbit)):
            art = np.clip(np.clip(light, 0, 1)[..., None] * COLOUR, 0, 255).astype(np.uint8)
            cv2.imwrite(str(DIR / f"09-kure-{name}-{layer}.png"), art)
    print("hazir")


if __name__ == "__main__":
    main()
