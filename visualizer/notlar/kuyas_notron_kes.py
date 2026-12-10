"""Kuyaş'ın nötron yıldızı katmanı ve yüzey haritası.

GPT resminden küre dolu disk, dışı kendi ışığı kadar görünür katman olur. Yüzey
haritası kırmızı cücenin haritasının gri tonlusudur: rengi katmanın ışığı verir.

    python visualizer/notlar/kuyas_notron_kes.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2] / "art"
CENTRE, RADIUS = (621, 603), 186


def main() -> None:
    a = np.asarray(Image.open(ART / "kaynak/kuyas/notron-gpt.png").convert("RGB"), np.float32)
    a = np.clip((a - 4) * 255 / 251, 0, 255)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    disc = np.clip((RADIUS + 3 - np.hypot(x - CENTRE[0], y - CENTRE[1])) / 5, 0, 1)
    alpha = np.maximum(disc, a.max(2) / 255)
    rgb = np.clip(a / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    rgb = np.where(disc[..., None] >= 1, a, rgb)
    Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA").save(
        ART / "katmanlar/kuyas/11-notron.png")
    Image.open(ART / "kaynak/kuyas/kizil-harita-gpt.png").convert("L").convert("RGB").save(
        ART / "katmanlar/kuyas/11-notron-harita.png")
    print("11-notron.png, 11-notron-harita.png")


if __name__ == "__main__":
    main()
