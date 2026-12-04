"""GPT'nin üç parlamasını (asa ucu, taç, kemer) taht katmanındaki yerlerine oturtur.

GPT parlamaları kapaktaki yerlerine tam koymuyor. Her birinin parlak çekirdeği bulunur,
taht katmanındaki karşılığının boyuna ölçeklenir ve oraya konur. Çıktılar taht katmanıyla
aynı tuvalde, sahnede `follow: taht` ile birlikte kalır.

Kullanım (depo kökünden): python visualizer/notlar/ay-ata/parlamalari_yerlestir.py
"""
import cv2
import numpy as np
from scipy import ndimage

KAT = 'art/katmanlar/ay-ata/'
# ad: (taht katmanında merkez, çekirdeğin olması gereken genişliği), soldan sağa, yukarıdan aşağı
HEDEF = {'asa': ((548, 80), 120), 'tac': ((845, 172), 60), 'kemer': ((837, 491), 62)}


def oku(yol):
    return cv2.imdecode(np.fromfile(yol, np.uint8), cv2.IMREAD_COLOR)


gpt = oku(KAT + '11-parlama-gpt.png')
taht = oku(KAT + '05-taht.png')
h, w = taht.shape[:2]
parlak = gpt.max(2)
etiket, _ = ndimage.label(cv2.dilate((parlak > 60).astype(np.uint8), np.ones((25, 25), np.uint8)))
parcalar = []
for i in range(1, etiket.max() + 1):
    ys, xs = np.nonzero((etiket == i) & (parlak > 60))
    if len(xs) > 200:
        parcalar.append((i, ys.mean(), xs.mean()))
parcalar.sort(key=lambda p: (p[1], p[2]))  # asa ve taç üstte (asa solda), kemer altta
ust = sorted(parcalar[:2], key=lambda p: p[2])
sira = {'asa': ust[0][0], 'tac': ust[1][0], 'kemer': parcalar[2][0]}

for ad, (merkez, genislik) in HEDEF.items():
    bolge = etiket == sira[ad]
    cekirdek = bolge & (parlak > 150)
    ys, xs = np.nonzero(cekirdek)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    olcek = genislik / max(xs.max() - xs.min(), 1)
    parca = np.where(bolge[..., None], gpt, 0).astype(np.uint8)
    donus = np.float32([[olcek, 0, merkez[0] - olcek * cx], [0, olcek, merkez[1] - olcek * cy]])
    cikti = cv2.warpAffine(parca, donus, (w, h), flags=cv2.INTER_AREA)
    cv2.imencode('.png', cikti)[1].tofile(KAT + f'11-parlama-{ad}.png')
    print(ad, 'ölçek', round(olcek, 2), '->', KAT + f'11-parlama-{ad}.png')
