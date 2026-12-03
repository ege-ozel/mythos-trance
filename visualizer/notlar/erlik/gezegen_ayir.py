"""Erlik: dönen gezegen katmanını ikiye ayırır, gökten kopuk görünmesin diye.

01-gezegen.png gezegenle birlikte çevresindeki koyu gökten yuvarlak bir parçayı taşır; o parça
dönünce gökte ayrı bir disk gibi durur. Ayrılınca:
  01-gezegen-hale.png     siyah zeminde ışık (ekran karışımı): koyu gök görünmez, yalnız ışıyan
                          kollar döner
  01-gezegen-cekirdek.png RGBA, yalnız kara küre: dönmez, halenin üstünde durur
"""
import cv2
import numpy as np
from PIL import Image

KAT = 'art/katmanlar/erlik/'
MERKEZ, CEKIRDEK = (1321.5, 249.0), 50  # gök pikseli; kara kürenin yarıçapı


if __name__ == '__main__':
    rgba = np.asarray(Image.open(KAT + '01-gezegen.png').convert('RGBA')).astype(np.float32)
    renk, alfa = rgba[..., :3], rgba[..., 3:] / 255
    hale = renk * alfa
    cv2.imwrite(KAT + '01-gezegen-hale.png', cv2.cvtColor(hale.astype(np.uint8), cv2.COLOR_RGB2BGR))
    y, x = np.mgrid[0:rgba.shape[0], 0:rgba.shape[1]]
    uzak = np.hypot(x - MERKEZ[0], y - MERKEZ[1])
    kure = np.clip(CEKIRDEK + 1.5 - uzak, 0, 3) / 3  # 3 px yumuşak kenar
    cekirdek = np.dstack([renk, kure[..., None] * alfa * 255]).astype(np.uint8)
    Image.fromarray(cekirdek, 'RGBA').save(KAT + '01-gezegen-cekirdek.png')
