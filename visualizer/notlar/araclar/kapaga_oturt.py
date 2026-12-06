"""Bir katmanı kapağa oturtmak için ölçek ve yer arar (kenar korelasyonu).

Kullanım (depo kökünden):
  python visualizer/notlar/araclar/kapaga_oturt.py <kapak.png> <katman.png> [en_kucuk en_buyuk]

Katmanın dolu kısmı (alfa ya da siyah olmayan pikseller) kırpılır, ölçek taranır; her ölçekte
Canny kenarları kapağın kenarlarında aranır. Çıktı sahne için: scale, origin (katmandaki
kırpım merkezi) ve target (kapakta o merkezin düştüğü yer), tuval 1672x941 pikselinde.
"""
import sys

import cv2
import numpy as np


def oku(yol, alfali=False):
    resim = cv2.imdecode(np.fromfile(yol, np.uint8), cv2.IMREAD_UNCHANGED)
    if resim.ndim == 2:
        resim = cv2.cvtColor(resim, cv2.COLOR_GRAY2BGR)
    return resim if alfali else resim[..., :3]


def kenar(bgr):
    gri = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (0, 0), 1.5)
    return cv2.GaussianBlur(cv2.Canny(gri, 40, 120).astype(np.float32), (0, 0), 2.0)


def oturt(kapak, katman, en_kucuk=0.5, en_buyuk=1.3):
    kapak = cv2.resize(kapak, (1672, 941), interpolation=cv2.INTER_AREA)
    if katman.shape[2] == 4:
        dolu, renk = katman[..., 3] > 40, katman[..., :3]
    else:
        renk = katman
        dolu = renk.max(2) > 25
    ys, xs = np.where(dolu)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    parca = renk[y0:y1, x0:x1].copy()
    parca[~dolu[y0:y1, x0:x1]] = 0
    hedef = kenar(kapak)
    en_iyi = (-1, None, None)
    for olcek in np.arange(en_kucuk, en_buyuk + 1e-9, 0.02):
        kucuk = cv2.resize(parca, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_AREA)
        if kucuk.shape[0] >= hedef.shape[0] or kucuk.shape[1] >= hedef.shape[1]:
            continue
        sonuc = cv2.matchTemplate(hedef, kenar(kucuk), cv2.TM_CCOEFF_NORMED)
        _, deger, _, yer = cv2.minMaxLoc(sonuc)
        if deger > en_iyi[0]:
            en_iyi = (deger, olcek, (yer[0] + kucuk.shape[1] / 2, yer[1] + kucuk.shape[0] / 2))
    deger, olcek, merkez = en_iyi
    origin = [round((x0 + x1) / 2), round((y0 + y1) / 2)]
    return {"score": round(float(deger), 3), "scale": round(float(olcek), 2), "origin": origin,
            "target": [round(merkez[0]), round(merkez[1])]}


if __name__ == '__main__':
    sinir = [float(a) for a in sys.argv[3:5]] or [0.5, 1.3]
    print(oturt(oku(sys.argv[1]), oku(sys.argv[2], alfali=True), *sinir))
