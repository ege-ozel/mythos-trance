"""Tulpar'ın üç parlamasını (alın taşı, göğüs yıldızı, kalça madalyonu) at katmanındaki yerlerine oturtur.

Parlamalar GPT'den tek görselde geldi (08-parlama-gpt.png, kapak koordinatlarında). Her biri
ayrılır ve at katmanının (05-tulpar.png) kendi koordinatlarında ölçülen yerine konur;
sahnede atla aynı ölçek/yer ile `follow: tulpar`.

Kullanım (depo kökünden): python visualizer/notlar/tulpar/parlamalari_yerlestir.py
"""
import cv2
import numpy as np
from scipy import ndimage

KAT = 'art/katmanlar/tulpar/'
FIGUR_OLCEK = 0.8  # sahnede atın ölçeği; parlamalar kapaktaki boylarında kalsın diye
# ad: at katmanında merkez (yukarıdan aşağı sırayla)
HEDEF = {'alin': (1078, 126), 'gogus': (1050, 437), 'kalca': (787, 552)}

gpt = cv2.imdecode(np.fromfile(KAT + '08-parlama-gpt.png', np.uint8), cv2.IMREAD_COLOR)
figur = cv2.imdecode(np.fromfile(KAT + '05-tulpar.png', np.uint8), cv2.IMREAD_COLOR)
h, w = figur.shape[:2]
parlak = gpt.max(2)
etiket, _ = ndimage.label(cv2.dilate((parlak > 60).astype(np.uint8), np.ones((25, 25), np.uint8)))
parcalar = []
for i in range(1, etiket.max() + 1):
    ys, xs = np.nonzero((etiket == i) & (parlak > 200))  # parlak çekirdeğin ortası
    if len(xs) > 10:
        parcalar.append((ys.mean(), xs.mean(), i))
parcalar.sort()
olcek = 1 / FIGUR_OLCEK
for (cy, cx, i), (ad, merkez) in zip(parcalar, HEDEF.items()):
    parca = np.where((etiket == i)[..., None], gpt, 0).astype(np.uint8)
    donus = np.float32([[olcek, 0, merkez[0] - olcek * cx], [0, olcek, merkez[1] - olcek * cy]])
    cikti = cv2.warpAffine(parca, donus, (w, h), flags=cv2.INTER_LINEAR)
    cv2.imencode('.png', cikti)[1].tofile(KAT + f'08-parlama-{ad}.png')
    print(ad, (round(cx), round(cy)), '->', merkez)
