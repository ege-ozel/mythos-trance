"""Yel Ana'nın dört parlamasını (alın, küpe, kolye, kemer) figür katmanındaki yerlerine oturtur.

Parlamalar GPT'den tek görselde geldi (08-parlama-gpt.png), kapağa göre yerleştirilmiş ama
birkaç piksel kaymış. Her biri ayrılır ve figür katmanının (05-yelana.png) kendi
koordinatlarında ölçülen yerine konur; sahnede figürle aynı ölçek/yer ile `follow: yelana`.

Kullanım (depo kökünden): python visualizer/notlar/yel-ana/parlamalari_yerlestir.py
"""
import cv2
import numpy as np
from scipy import ndimage

KAT = 'art/katmanlar/yel-ana/'
FIGUR_OLCEK = 0.92  # sahnede figürün ölçeği; parlamalar kapaktaki boylarında kalsın diye
# ad: figür katmanında merkez (yukarıdan aşağı sırayla)
HEDEF = {'alin': (862, 110), 'kupe': (827, 189), 'kolye': (867, 245), 'kemer': (912, 412)}

gpt = cv2.imdecode(np.fromfile(KAT + '08-parlama-gpt.png', np.uint8), cv2.IMREAD_COLOR)
figur = cv2.imdecode(np.fromfile(KAT + '05-yelana.png', np.uint8), cv2.IMREAD_COLOR)
h, w = figur.shape[:2]
parlak = gpt.max(2)
etiket, _ = ndimage.label(cv2.dilate((parlak > 60).astype(np.uint8), np.ones((25, 25), np.uint8)))
parcalar = []
for i in range(1, etiket.max() + 1):
    ys, xs = np.nonzero((etiket == i) & (parlak > 60))
    if len(xs) > 50:
        parcalar.append((ys.mean(), xs.mean(), i))
parcalar.sort()
olcek = 1 / FIGUR_OLCEK
for (cy, cx, i), (ad, merkez) in zip(parcalar, HEDEF.items()):
    parca = np.where((etiket == i)[..., None], gpt, 0).astype(np.uint8)
    donus = np.float32([[olcek, 0, merkez[0] - olcek * cx], [0, olcek, merkez[1] - olcek * cy]])
    cikti = cv2.warpAffine(parca, donus, (w, h), flags=cv2.INTER_LINEAR)
    cv2.imencode('.png', cikti)[1].tofile(KAT + f'08-parlama-{ad}.png')
    print(ad, (round(cx), round(cy)), '->', merkez)
