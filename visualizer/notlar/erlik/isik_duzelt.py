"""Erlik ışık katmanı: her parçayı ait olduğu yere oturtur (kaynak kutu, kaynak merkez, ölçek, hedef merkez)."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
src = cv2.imdecode(np.fromfile(L + '07-isik.png', np.uint8), 1)

def build(parts):
    out = np.zeros_like(src)
    for (x0, y0, x1, y1), (cx, cy), s, (tx, ty) in parts:
        piece = np.zeros_like(src); piece[y0:y1, x0:x1] = src[y0:y1, x0:x1]
        M = np.float32([[s, 0, tx - s * cx], [0, s, ty - s * cy]])
        out = np.maximum(out, cv2.warpAffine(piece, M, (src.shape[1], src.shape[0]), flags=cv2.INTER_CUBIC))
    return out

RUNLER = [  # taht sütunlarının ortasına, biraz daha dışa ve iri; alttakiler kolların üstünde değil
    ((655, 145, 705, 278), (677, 212.5), 1.1, (657, 168)),     # sol üst rünler
    ((980, 145, 1022, 278), (999, 212.5), 1.1, (1011, 168)),   # sağ üst rünler
    ((655, 330, 705, 436), (677, 381), 0.36, (657, 286)),      # sol alt rünler, halka ile omuz arasına
    ((980, 330, 1022, 436), (998, 381), 0.36, (1011, 286)),     # sağ alt rünler
]
GOZLER = [
    ((795, 228, 882, 264), (836.2, 246.5), 0.85, (837, 216.5)), # Erlik'in gözleri
    ((810, 462, 864, 492), (836.1, 476.7), 1.35, (834.5, 491)), # kemerdeki kafatası
]
KILIC = [((530, 330, 650, 810), (590, 570), 1.0, (566, 555))]  # kılıç (eski kaydırma -24,-15)
IBLIS = [  # iblisler katmanının kendi pikselleri
    ((185, 605, 257, 645), (220.8, 624.2), 1.25, (244.5, 574)),
    ((1322, 605, 1390, 645), (1354.2, 623.9), 1.2, (1450, 566.5)),
]
# Parçalar ayrı katman: güç eğrisinde sırayla uyanırlar (gözler, rünler, kılıç).
for name, parts in (('07-isik-taht.png', RUNLER + GOZLER + KILIC), ('07-isik-goz.png', GOZLER),
                    ('07-isik-run.png', RUNLER),  # kılıç: kilic_isik.py (bıçağın kendi pikselleri)
                    ('07-isik-iblis.png', IBLIS)):
    ok, buf = cv2.imencode('.png', build(parts)); buf.tofile(L + name)
print('ok')
