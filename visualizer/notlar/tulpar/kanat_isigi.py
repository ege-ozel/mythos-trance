"""Kanatların parlak tüylerinden ayrı bir ışık katmanı çıkarır (yıldırım gibi kökten uca yanar).

Kanat katmanının parlak kısımları siyah zeminde: 04-kanat-isik.png. Sahnede kanatlarla aynı
yerde (`follow: kanatlar`), screen; `draw` ile iki kanadın köklerinin ortasından çizilir.

Kullanım (depo kökünden): python visualizer/notlar/tulpar/kanat_isigi.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/tulpar/'

kanat = cv2.imdecode(np.fromfile(KAT + '04-kanatlar.png', np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
parlak = kanat.max(2)
oran = np.clip((parlak - 110) / 90, 0, 1)
isik = kanat * oran[..., None]
cv2.imencode('.png', np.clip(isik, 0, 255).astype(np.uint8))[1].tofile(KAT + '04-kanat-isik.png')
print('yazıldı:', KAT + '04-kanat-isik.png')
