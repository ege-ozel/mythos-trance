"""Takımyıldız katmanındaki pusula çarkını kendi katmanına ayırır (pasaj geçişlerinde döner).

Maske: çark dairesi ve dört kolu (oklar dahil); yandaki takımyıldızlara değmez.
- 02-pusula.png: yalnız çark, siyah zeminde (sahnede `follow: takimyildiz`, kendi merkezinde döner),
- 02-takimyildiz-pusulasiz.png: çarkı çıkarılmış takımyıldızlar.

Kullanım (depo kökünden): python visualizer/notlar/tulpar/pusula_ayir.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/tulpar/'
MERKEZ = (1258, 478)  # çarkın merkezi, takımyıldız katmanında

kat = cv2.imdecode(np.fromfile(KAT + '02-takimyildiz.png', np.uint8), cv2.IMREAD_COLOR)
h, w = kat.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
dx, dy = xx - MERKEZ[0], yy - MERKEZ[1]
maske = (np.hypot(dx, dy) < 97) | ((abs(dy) < 16) & (abs(dx) < 114)) | ((abs(dx) < 18) & (dy > -112) & (dy < 130))
alfa = cv2.GaussianBlur(maske.astype(np.float32), (0, 0), 1.5)
pusula = kat.astype(np.float32) * alfa[..., None]
kalan = kat.astype(np.float32) * (1 - alfa[..., None])
cv2.imencode('.png', pusula.astype(np.uint8))[1].tofile(KAT + '02-pusula.png')
cv2.imencode('.png', kalan.astype(np.uint8))[1].tofile(KAT + '02-takimyildiz-pusulasiz.png')
print('yazıldı: 02-pusula.png, 02-takimyildiz-pusulasiz.png')
