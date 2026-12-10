"""Yel Ana'nın akan göğü: GPT'nin dört resmini yatayda dikişsiz yapar.

1 uzak gök (opak), 2 orta bulutlar, 3 rüzgâr telleri, 4 alçak sis (2-4 siyah zeminli).
Kaynaklar: art/katmanlar/yel-ana/kaynak/akis-N.png

    python visualizer/notlar/yel_ana_gok_akisi.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "yel-ana"
SIZE = (1672, 941)
OVERLAP = 260  # sağ kenarın bu kadarı sol kenarın içine eritilir

for number, name in enumerate(("uzak", "bulut", "tel", "sis"), 1):
    image = Image.open(FOLDER / "kaynak" / f"akis-{number}.png").convert("RGB").resize(SIZE, Image.LANCZOS)
    pixels = np.asarray(image, dtype=np.float32)
    t = np.linspace(0.0, 1.0, OVERLAP)[None, :, None]
    t = t * t * (3 - 2 * t)
    loop = pixels[:, :-OVERLAP].copy()
    loop[:, :OVERLAP] = pixels[:, -OVERLAP:] * (1 - t) + pixels[:, :OVERLAP] * t
    Image.fromarray(loop.round().astype(np.uint8)).resize(SIZE, Image.LANCZOS).save(FOLDER / f"11-akis-{name}.png")
