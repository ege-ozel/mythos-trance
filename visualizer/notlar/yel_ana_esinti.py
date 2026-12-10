"""Yel Ana için yatayda dikişsiz iki rüzgâr katmanı: arkada geniş tutamlar, önde ince hızlı teller.

Sahnede `scroll` efektiyle sağdan sola akar; yüksek enerjili bölümlerde hızlanır.

    python visualizer/notlar/yel_ana_esinti.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
WIDTH, HEIGHT = 1672, 941
PALE, WHITE = np.array([150.0, 190.0, 255.0]), np.array([240.0, 248.0, 255.0])


def strands(seed, bundles, top, bottom, length, spread, thickness, strength):
    """Tutam tutam ince teller; x ekseninde resmin genişliğiyle tekrar eder."""
    rng = np.random.default_rng(seed)
    density = np.zeros((HEIGHT, WIDTH))
    rows = np.arange(HEIGHT)[:, None]
    for number in range(bundles):
        # Tutamlar yüksekliğe eşit dağılır, üst üste yığılmaz.
        y0 = top + (bottom - top) * (number + rng.uniform(0.1, 0.9)) / bundles
        x0 = rng.uniform(0, WIDTH)
        span = rng.uniform(*length)
        bend, phase = rng.uniform(18, 55), rng.uniform(0, 2 * np.pi)
        waves = rng.integers(1, 4)
        for _ in range(rng.integers(4, 10)):
            own = int(span * rng.uniform(0.5, 1.0))
            xs = x0 + rng.uniform(0, span - own + 1) + np.arange(own)
            along = np.arange(own) / own
            path = (y0 + rng.normal(0, spread) + bend * np.sin(2 * np.pi * waves * xs / WIDTH + phase)
                    + 7 * np.sin(2 * np.pi * (waves + 5) * xs / WIDTH + rng.uniform(0, 6.3)))
            taper = np.sin(np.pi * along) ** 1.6 * rng.uniform(0.35, 1.0)
            thick = rng.uniform(*thickness)
            line = np.exp(-((rows - path[None, :]) / thick) ** 2) * taper[None, :]
            np.add.at(density.T, np.mod(xs.astype(int), WIDTH), line.T)
    soft = gaussian_filter(density, (7, 22), mode=("constant", "wrap"))
    return np.clip(strength * (density + 0.9 * soft), 0.0, 1.0)


def save(name, density):
    colour = PALE + (WHITE - PALE) * np.clip(density * 1.4 - 0.3, 0.0, 1.0)[..., None]
    Image.fromarray(np.dstack([colour, density * 255.0]).round().astype(np.uint8), "RGBA").save(FOLDER / name)


save("10-esinti-arka.png", strands(11, 15, 90, 720, (520, 1200), 11.0, (1.2, 3.2), 0.42))
save("10-esinti-on.png", strands(23, 7, 470, 830, (380, 900), 7.0, (0.8, 2.0), 0.50))
