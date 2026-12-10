"""Ülgen'in iki girdabını üç halkaya böler: iç (güneş), orta (bulut sarmalı), dış (yıldız kolu).

Işık siyah üstünde olduğundan halkalar toplandığında resmin kendisi çıkar:
geçişlerde ağırlıklar birbirini 1'e tamamlar (sahnede orta ve dış "add").

    python visualizer/notlar/ulgen_girdap_halka.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ulgen"
SPIRALS = {"02-girdap-sol": (274, 321), "03-girdap-sag": (1384, 306)}
CUTS = (100, 200)  # halka sınırları, resim pikseli
FEATHER = 16  # geçişin yarı genişliği


def main() -> None:
    for name, (cx, cy) in SPIRALS.items():
        art = np.asarray(Image.open(FOLDER / f"{name}.png").convert("RGB"), np.float32)
        y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
        radius = np.hypot(x - cx, y - cy)
        past = [np.clip((radius - cut + FEATHER) / (2 * FEATHER), 0, 1) for cut in CUTS]
        past = [p * p * (3 - 2 * p) for p in past]
        weights = {"ic": 1 - past[0], "orta": past[0] - past[1], "dis": past[1]}
        for ring, weight in weights.items():
            part = np.round(art * weight[..., None]).astype(np.uint8)
            Image.fromarray(part).save(FOLDER / f"{name}-{ring}.png")
            print(f"{name}-{ring}.png")


if __name__ == "__main__":
    main()
