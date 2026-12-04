"""Ay Ata ornamentinin alt frizini kapaktakiyle değiştirir.

GPT'nin verdiği frizde kıvrımlar çizginin altına sarkıyor; kapaktaki dümdüz. Yan ve üst
süsler GPT'den kalır, alt friz (madalyonla) kapaktan, karanlık zemini yumuşakça atılarak
alınır. Çıktı: 07-ornament-duz.png (siyah zemin, sahnede key black + screen).

Kullanım (depo kökünden): python visualizer/notlar/ay-ata/alt_friz_kapaktan.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/ay-ata/'
X0, X1 = 455, 1220  # frizin uçları (tuval pikseli)
UST, ALT = 864, 928  # harflerin altından frizin altına
MADALYON, YARICAP = (835, 888), 50
PARLAT, GOLGE = 1.7, 0.8  # kapaktaki frizin parlatılması; altındaki gölgenin koyuluğu


def oku(yol, bayrak):
    return cv2.imdecode(np.fromfile(yol, np.uint8), bayrak)


orn = oku(KAT + '07-ornament.png', cv2.IMREAD_COLOR)
h, w = orn.shape[:2]  # 1671x941
kapak = cv2.resize(oku('art/kapaklar/6.AyAta.png', cv2.IMREAD_COLOR), (w, h),
                   interpolation=cv2.INTER_AREA)
y, x = np.mgrid[0:h, 0:w]
bolge = ((y >= UST) & (y < ALT)) | (np.hypot(x - MADALYON[0], y - MADALYON[1]) <= YARICAP)
bolge &= (x >= X0) & (x <= X1)
orn[(y >= 840) & (x >= 400) & (x <= 1270)] = 0  # GPT'nin frizi gider
parlak = kapak.max(2).astype(np.float32)
kat = np.clip((parlak - 30) / 50, 0, 1)[..., None]  # karanlık zemin atılır
yumusak = cv2.GaussianBlur(bolge.astype(np.float32), (0, 0), 2)[..., None]
friz = np.clip(kapak * kat * yumusak * PARLAT, 0, 255).astype(np.uint8)
orn = np.maximum(orn, friz)
cv2.imencode('.png', orn)[1].tofile(KAT + '07-ornament-duz.png')
# Kapakta frizin arkası karanlık; sahnede cüppe görünür. Altına yumuşak bir gölge serilir.
dolu = cv2.dilate((kat[..., 0] * yumusak[..., 0] > 0.25).astype(np.uint8), np.ones((9, 9), np.uint8))
golge = np.clip(cv2.GaussianBlur(dolu.astype(np.float32), (0, 0), 8) * 1.6, 0, 1) * GOLGE
siyah = np.zeros((h, w, 4), np.uint8)
siyah[..., 3] = (golge * 255).astype(np.uint8)
cv2.imencode('.png', siyah)[1].tofile(KAT + '07-friz-golge.png')
print('yazıldı:', KAT + '07-ornament-duz.png', KAT + '07-friz-golge.png')
