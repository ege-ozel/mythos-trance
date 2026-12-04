"""Kuyaş: ön bulutu sol ve sağ yarıya böler; perde gibi iki yana açılıp kapansın diye.

Yeşil zemin sahnenin kendi anahtarıyla (assets.load_layer) çıkarılır; yarılar ortada
yumuşak bir dikişle ayrılır ve saydamlığı kendinde taşıyan RGBA olarak yazılır:
  09-on-bulut-sol.png, 09-on-bulut-sag.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.assets import load_layer

KAT = Path('art/katmanlar/kuyas')
ORTA, DIKIS = 836.0, 60.0  # yarıların ayrıldığı yer; yumuşak geçişin genişliği (px)

if __name__ == '__main__':
    rgba = load_layer(KAT / '09-on-bulut.png', 'green').astype(np.float32)
    alfa = rgba[..., 3:] / 255.0
    renk = np.where(alfa > 0, rgba[..., :3] / np.maximum(alfa, 1e-3), 0)
    x = np.arange(rgba.shape[1], dtype=np.float32)
    sol = np.clip((ORTA + DIKIS / 2 - x) / DIKIS, 0, 1)[None, :, None]
    for ad, pay in (('sol', sol), ('sag', 1 - sol)):
        yari = np.dstack([renk, alfa * pay * 255]).clip(0, 255).astype(np.uint8)
        Image.fromarray(yari, 'RGBA').save(KAT / f'09-on-bulut-{ad}.png')
