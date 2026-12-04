"""Mergen'in iki parlamasını (miğferdeki taş, ok ucu) figür katmanındaki yerlerine oturtur.

Parlamalar GPT'den tek görselde geldi (07-parlama-gpt.png, kapak koordinatlarında). Her biri
ayrılır ve figür katmanının (04-mergen.png) kendi koordinatlarında ölçülen yerine konur;
sahnede figürle aynı ölçek/yer ile `follow: mergen`.

Kullanım (depo kökünden): python visualizer/notlar/mergen/parlamalari_yerlestir.py
"""
import cv2
import numpy as np
from scipy import ndimage

KAT = 'art/katmanlar/mergen/'
FIGUR_OLCEK = 1.04  # sahnede figürün ölçeği; parlamalar kapaktaki boylarında kalsın diye
# ad: figür katmanında merkez (soldan sağa)
HEDEF = {'migfer': (728, 163), 'ok': (1268, 250)}

gpt = cv2.imdecode(np.fromfile(KAT + '07-parlama-gpt.png', np.uint8), cv2.IMREAD_COLOR)
figur = cv2.imdecode(np.fromfile(KAT + '04-mergen.png', np.uint8), cv2.IMREAD_COLOR)
h, w = figur.shape[:2]
parlak = gpt.max(2)
etiket, _ = ndimage.label(cv2.dilate((parlak > 60).astype(np.uint8), np.ones((25, 25), np.uint8)))
parcalar = []
for i in range(1, etiket.max() + 1):
    ys, xs = np.nonzero((etiket == i) & (parlak > 200))  # parlak çekirdeğin ortası
    if len(xs) > 20:
        parcalar.append((xs.mean(), ys.mean(), i))
parcalar.sort()
olcek = 1 / FIGUR_OLCEK
for (cx, cy, i), (ad, merkez) in zip(parcalar, HEDEF.items()):
    parca = np.where((etiket == i)[..., None], gpt, 0).astype(np.uint8)
    donus = np.float32([[olcek, 0, merkez[0] - olcek * cx], [0, olcek, merkez[1] - olcek * cy]])
    cikti = cv2.warpAffine(parca, donus, (w, h), flags=cv2.INTER_LINEAR)
    cv2.imencode('.png', cikti)[1].tofile(KAT + f'07-parlama-{ad}.png')
    print(ad, (round(cx), round(cy)), '->', merkez)
