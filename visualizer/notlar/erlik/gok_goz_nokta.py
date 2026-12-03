"""Erlik: gökteki büyük kafatasının göz bebekleri (18-gok-goz-nokta.png), gök katmanının piksel uzayında.

Kapakta göz çukurlarında küçük ışık noktaları var; gökte çukurların ortasına konur.
Siyah zemin, screen ile eklenir; güç eğrisiyle yalnızca parçanın girdiği yerlerde belirir.
Her göz ayrı dosya (sol, sag): sahnede her biri kendi noktası çevresinde büyüyüp küçülür (swell).
"""
import cv2
import numpy as np

KAT = "art/katmanlar/erlik/"
GOZLER = {"sol": (300, 219), "sag": (405, 235)}
RENK = np.array([90, 255, 120], float)  # BGR: Erlik yeşili
ÇEKİRDEK = np.array([210, 255, 225], float)

gok = cv2.imdecode(np.fromfile(KAT + "01-gok-koyu.png", np.uint8), -1)
h, w = gok.shape[:2]
for ad, (x, y) in GOZLER.items():
    hale = np.zeros((h, w), float)
    öz = np.zeros((h, w), float)
    cv2.circle(hale, (x, y), 2, 1.0, -1)
    cv2.circle(öz, (x, y), 1, 1.0, -1)
    hale = np.clip(cv2.GaussianBlur(hale, (0, 0), 2.5) * 1.4, 0, 1)
    öz = np.clip(cv2.GaussianBlur(öz, (0, 0), 0.6) * 1.2, 0, 1)
    ışık = hale[..., None] * RENK * 0.6 + öz[..., None] * ÇEKİRDEK * 0.7
    ok, veri = cv2.imencode(".png", np.clip(ışık, 0, 255).astype(np.uint8))
    veri.tofile(KAT + f"18-gok-goz-nokta-{ad}.png")
