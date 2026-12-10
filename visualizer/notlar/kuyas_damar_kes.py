"""Kuyaş'ın gök damarlarını ayrı bir ışık katmanı olarak keser.

`08-isima.png`'den ortadaki büyük dairenin dışında, damarların yaklaşık yüzde
70'ine kadar olan kuşak kalır; iki kenarı yumuşaktır. Sahnede `isima-damar`
katmanı yalnız parçanın gür yerlerinde bunun ışığını ekler.

    python visualizer/notlar/kuyas_damar_kes.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kuyas"
CENTRE = (830, 330)
INNER = 290, 60  # bu yarıçapın içi (orta daire) boş; sonraki 60 pikselde açılır
OUTER = 590, 470  # damarların ~%70'i: bu elipsin çevresinde yumuşakça söner
BOTTOM = 620, 80  # bunun altında bulutlar başlar


def smooth(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def main() -> None:
    art = np.asarray(Image.open(FOLDER / "08-isima.png").convert("RGB"), np.float32)
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]].astype(np.float32)
    x -= CENTRE[0]
    mask = smooth((np.hypot(x, y - CENTRE[1]) - INNER[0]) / INNER[1])
    mask *= 1 - smooth((np.hypot(x / OUTER[0], (y - CENTRE[1]) / OUTER[1]) - 0.9) / 0.2)
    mask *= 1 - smooth((y - BOTTOM[0]) / BOTTOM[1])
    Image.fromarray(np.round(art * mask[..., None]).astype(np.uint8)).save(FOLDER / "08-isima-damar.png")
    print("08-isima-damar.png")


if __name__ == "__main__":
    main()
