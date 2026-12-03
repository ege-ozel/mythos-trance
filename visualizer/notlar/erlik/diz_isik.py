"""Erlik: dizlerdeki iki kafatasının göz ışığı (17-diz-isik.png), sönük tahtın piksel uzayında.

Göz çukurları sönük tahtta en karanlık noktalar olarak bulundu. Siyah zemin, screen ile eklenir.
"""
import cv2
import numpy as np

KAT = "art/katmanlar/erlik/"
GOZLER = [(617, 568), (645, 565), (1034, 566), (1060, 566)]
RENK = np.array([90, 255, 120], float)  # BGR: Erlik yeşili
ÇEKİRDEK = np.array([200, 255, 220], float)

taht = cv2.imdecode(np.fromfile(KAT + "10-taht-sonuk.png", np.uint8), -1)
h, w = taht.shape[:2]
hale = np.zeros((h, w), float)
öz = np.zeros((h, w), float)
for x, y in GOZLER:
    cv2.ellipse(hale, (x, y), (8, 6), 0, 0, 360, 1.0, -1)
    cv2.ellipse(öz, (x, y), (4, 3), 0, 0, 360, 1.0, -1)
hale = np.clip(cv2.GaussianBlur(hale, (0, 0), 7) * 2.2, 0, 1)
öz = np.clip(cv2.GaussianBlur(öz, (0, 0), 1.5) * 1.5, 0, 1)
ışık = hale[..., None] * RENK * 0.85 + öz[..., None] * ÇEKİRDEK
çıktı = np.clip(ışık, 0, 255).astype(np.uint8)
ok, veri = cv2.imencode(".png", çıktı)
veri.tofile(KAT + "17-diz-isik.png")
