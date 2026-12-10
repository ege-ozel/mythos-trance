"""Kuyaş'ın gök ışımasından ortadaki güneş benzeri parlak göbeği söndürür.

Kullanıcı kararı: arkada yalnız hale ve gök damarları görünsün. Resmin kendisi
ortada karartılır (opaklık değil parlaklık), dışarı doğru yumuşakça aslına döner.

    python visualizer/notlar/kuyas_gobek_sondur.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kuyas"
CENTRE = (830, 322)  # halenin merkezi
DIM = 80, 400  # bu yarıçapın içi en sönük; buraya gelince resim aslı gibi
LEFT = 0.26  # göbekte kalan parlaklık


def main() -> None:
    art = np.asarray(Image.open(FOLDER / "08-isima.png").convert("RGB"), np.float32)
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    v = np.clip((np.hypot(x - CENTRE[0], y - CENTRE[1]) - DIM[0]) / (DIM[1] - DIM[0]), 0, 1)
    gain = LEFT + (1 - LEFT) * v * v * (3 - 2 * v)
    Image.fromarray(np.round(art * gain[..., None]).astype(np.uint8)).save(FOLDER / "08-isima-damarlar.png")
    print("08-isima-damarlar.png")


if __name__ == "__main__":
    main()
