"""Athena'nın tepe süslerini küçültüp köşelere çeker; gökteki iri gözlerin üstünü kapatıyorlardı.

    python visualizer/notlar/athena_tepe_susu.py
"""
from pathlib import Path

from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "athena"
art = Image.open(FOLDER / "ornament-tepe.png").convert("RGB")
small = Image.new("RGB", art.size, (0, 0, 0))
SCALE = 0.52
for box, left in (((10, 35, 420, 168), True), ((1252, 35, 1662, 168), False)):
    part = art.crop(box)
    part = part.resize((round(part.width * SCALE), round(part.height * SCALE)), Image.LANCZOS)
    x = box[0] if left else box[2] - part.width
    y = round((box[1] + box[3]) / 2 - part.height / 2)
    small.paste(part, (x, y))
small.save(FOLDER / "ornament-tepe-kose.png")
