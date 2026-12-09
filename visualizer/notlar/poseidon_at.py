"""Poseidon: dalga katmanından üç köpük atını ayrı RGBA katmanına çıkarır (19-kopuk-atlar.png).

Kullanım: python visualizer/notlar/poseidon_at.py [--onizleme kare.png]
At gövdesi ve yelesi dalga katmanının kendi pikselleridir; çokgen yalnız alt dalga tepesini dışarıda bırakır.
"""
import sys
import cv2
import numpy as np

D = "art/katmanlar/poseidon/"
# (başlangıç x, y), kırpma görüntüsünde 3 kat büyütülmüş koordinatlar
POLY = {
    "sol": ((330, 80), [(30, 230), (100, 80), (300, 50), (600, 70), (630, 260), (560, 330), (300, 335), (200, 320),
                         (190, 285), (100, 300), (30, 270)]),
    "sag1": ((1020, 20), [(160, 230), (150, 120), (300, 40), (450, 30), (540, 50), (610, 200), (590, 270),
                           (480, 270), (440, 330), (330, 340), (230, 300)]),
    "sag2": ((1220, 90), [(80, 170), (250, 70), (400, 60), (500, 150), (530, 240), (460, 280), (400, 330),
                           (300, 300), (220, 260), (120, 240)]),
}

im = cv2.imread(D + "02-dalga.png", cv2.IMREAD_UNCHANGED)
h, w = im.shape[:2]
mask = np.zeros((h, w), np.float32)
for (ox, oy), pts in POLY.values():
    p = np.array([[ox + x / 3, oy + y / 3] for x, y in pts], np.float32)
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=4)
    mask = np.maximum(mask, m.astype(np.float32) / 255)
mask = cv2.GaussianBlur(mask, (0, 0), 3.0)
out = im.copy()
out[..., 3] = (im[..., 3] * mask).astype(np.uint8)
cv2.imwrite(D + "19-kopuk-atlar.png", out)
print("kapsam %.2f%%" % (100 * (out[..., 3] > 128).mean()))
if len(sys.argv) > 2:
    a = out[..., 3:4] / 255.0
    cv2.imwrite(sys.argv[2], (out[..., :3] * a + 30 * (1 - a)).astype(np.uint8))
