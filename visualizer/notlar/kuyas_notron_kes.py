"""Kuyaş'ın nötron yıldızı katmanı ve yüzey haritası: yalnız küre ve ince ışıması.

GPT resminde çapraz ışın ve manyetik yaylar var; kullanıcı istemedi. Her
yarıçapta çember boyunca ortanca renk alınır: ışın ve yaylar düşer, küre, kenarı
ve yumuşak ışıması kalır. Yüzeyi kırmızı cücenin gri tonlu haritası verir.

    python visualizer/notlar/kuyas_notron_kes.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates, uniform_filter1d

ART = Path(__file__).resolve().parents[2] / "art"
CENTRE, RADIUS = (621, 603), 186
GLOW = 1.4  # ışıma bu kadar yarıçapta biter
SMEAR = 1 / 45  # haritanın bu payı kadar yana bulanık: hızlı dönüş titremeden okunur


def main() -> None:
    a = np.asarray(Image.open(ART / "kaynak/kuyas/notron-gpt.png").convert("RGB"), np.float32)
    a = np.clip((a - 4) * 255 / 251, 0, 255)
    radii = np.arange(0, int(RADIUS * GLOW) + 2)
    angles = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    xs = CENTRE[0] + np.outer(radii, np.cos(angles))
    ys = CENTRE[1] + np.outer(radii, np.sin(angles))
    ring = np.stack([np.median(map_coordinates(a[..., c], [ys, xs], order=1), axis=1)
                     for c in range(3)], axis=1)
    ring = gaussian_filter1d(ring, 1.0, axis=0)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    r = np.hypot(x - CENTRE[0], y - CENTRE[1])
    colour = np.stack([np.interp(r, radii, ring[:, c]) for c in range(3)], axis=2)
    fade = np.clip((RADIUS * GLOW - r) / (RADIUS * (GLOW - 1.08)), 0, 1)
    colour *= (fade * fade * (3 - 2 * fade))[..., None]
    disc = np.clip((RADIUS + 3 - r) / 5, 0, 1)
    alpha = np.maximum(disc, colour.max(2) / 255)
    rgb = np.clip(colour / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    rgb = np.where(disc[..., None] >= 1, colour, rgb)
    Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA").save(
        ART / "katmanlar/kuyas/11-notron.png")
    grey = np.asarray(Image.open(ART / "kaynak/kuyas/kizil-harita-gpt.png").convert("L"), np.float32)
    streaks = uniform_filter1d(grey, max(int(grey.shape[1] * SMEAR), 1), axis=1, mode="wrap")
    # bulanıklık karşıtlığı düşürür; geri açılır
    streaks = np.clip(grey.mean() + (streaks - streaks.mean()) * grey.std() / streaks.std(), 0, 255)
    Image.fromarray(streaks.astype(np.uint8)).convert("RGB").save(
        ART / "katmanlar/kuyas/11-notron-harita.png")
    print("11-notron.png, 11-notron-harita.png")


if __name__ == "__main__":
    main()
