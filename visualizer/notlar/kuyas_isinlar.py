"""Kuyaş'ın ateş ışınları: kapakta başının ve omuzlarının çevresindeki ışık patlaması, kodla çizilir.

İki katman (13-isin-1/2) ters yönde çok yavaş döner; sesle parlar. Ortası boştur (güneş diski görünsün).
Çalıştır: python visualizer/notlar/kuyas_isinlar.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kuyas"
SIZE, MID = 900, 450
GOLD, CORE = (30, 165, 255), (150, 225, 255)  # BGR
BLUE, PALE = (255, 140, 35), (255, 240, 205)  # the neutron star's light


def burst(seed, count):
    random = np.random.default_rng(seed)
    wide, thin = np.zeros((SIZE, SIZE), "f4"), np.zeros((SIZE, SIZE), "f4")
    for number in range(count):
        angle = (number + random.uniform(-0.4, 0.4)) / count * 2 * np.pi
        reach = 270 + 175 * random.random() ** 1.5
        radius = np.linspace(110, reach, 26)
        bend = np.cumsum(random.normal(0, 0.012, radius.size))
        points = np.stack([MID + radius * np.cos(angle + bend), MID + radius * np.sin(angle + bend)], 1)
        strength = random.uniform(0.6, 1.0)
        for i in range(radius.size - 1):
            fade = strength * (1 - i / radius.size) ** 0.9
            a, b = tuple(np.round(points[i]).astype(int)), tuple(np.round(points[i + 1]).astype(int))
            cv2.line(wide, a, b, fade, 11 if i < 8 else 5, cv2.LINE_AA)
            cv2.line(thin, a, b, fade, 2, cv2.LINE_AA)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    r = np.hypot(x - MID, y - MID)
    inner = np.clip((r - 105) / 90, 0, 1)
    glow = (1.3 * cv2.GaussianBlur(wide, (0, 0), 4) + 2.2 * cv2.GaussianBlur(wide, (0, 0), 18)) * inner
    thin = thin * inner
    out = glow[..., None] * np.array(GOLD, "f4") + thin[..., None] * np.array(CORE, "f4")
    return np.clip(out, 0, 255).astype(np.uint8)


def blued(art):
    """The same light in the neutron star's blue: its brightness kept, hot spots going pale."""
    v = art.astype("f4").max(axis=2, keepdims=True) / 255
    hot = np.clip((v - 0.7) / 0.3, 0, 1)
    return np.clip(v * (np.array(BLUE, "f4") * (1 - hot) + np.array(PALE, "f4") * hot), 0, 255).astype(np.uint8)


def main():
    for number, (seed, count) in enumerate(((7, 110), (23, 80)), 1):
        art = burst(seed, count)
        cv2.imwrite(str(DIR / f"13-isin-{number}.png"), art)
        # The neutron star's rays turn fast: fewer of them, so the eye can follow the turn.
        cv2.imwrite(str(DIR / f"13-isin-{number}-mavi.png"), blued(np.minimum(burst(seed + 5, count * 2 // 5) * 1.3, 255).astype(np.uint8)))
    for ring in ("ic", "dis"):  # the halo's two rings, recoloured
        art = cv2.imread(str(DIR / f"02-hale-{ring}.png"), cv2.IMREAD_UNCHANGED)
        out = art.copy()
        out[..., :3] = blued(art[..., :3])
        cv2.imwrite(str(DIR / f"02-hale-{ring}-mavi.png"), out)
    print("hazir")


if __name__ == "__main__":
    main()
