"""Kuyaş'ın güneş hüzmesinden titreme kareleri: her karede başka ışınlar parlar.

Resim bükülmez, ışınlar yerinde kalır; yalnız açıya göre parlaklıkları değişir.
Merkez her karede aynıdır. Sahnede `huzme` katmanının `looks.files`'ı bunları
vuruşta sırayla gösterir.

    python visualizer/notlar/kuyas_huzme_kare.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "kuyas"
CENTRE = (836, 344)
CORE, FULL = 60, 190  # bu yarıçapın içi hiç değişmez; dışında titreme tam
DEPTH = 0.55  # ışınların parlaklığı en çok bu oranda artar ya da azalır
FRAMES = 3  # asıl resme ek kareler


def main() -> None:
    art = np.asarray(Image.open(FOLDER / "10-huzme.png").convert("RGB"), np.float32)
    y, x = np.mgrid[0:art.shape[0], 0:art.shape[1]]
    angle = np.arctan2(y - CENTRE[1], x - CENTRE[0])
    out = np.clip((np.hypot(x - CENTRE[0], y - CENTRE[1]) - CORE) / (FULL - CORE), 0, 1)
    out = out * out * (3 - 2 * out)
    random = np.random.default_rng(4)
    for number in range(2, 2 + FRAMES):
        # Çeşitli sıklıkta dalgalar: tam sayı olduklarından çemberde dikiş olmaz.
        wave = sum(np.sin(count * angle + random.uniform(0, 2 * np.pi)) for count in (7, 13, 23)) / 3
        gain = 1 + DEPTH * np.clip(wave * 1.8, -1, 1) * out
        frame = np.clip(art * gain[..., None], 0, 255).astype(np.uint8)
        Image.fromarray(frame).save(FOLDER / f"10-huzme-f{number}.png")
        print(f"10-huzme-f{number}.png")


if __name__ == "__main__":
    main()
