"""Umay: avuçların üstündeki ışık küreleri (kapakta var, figür katmanında yok). Siyah zemin, screen ile biner."""
import cv2, numpy as np
H, W = 941, 1672
orbs = [(470, 540), (1150, 605)]  # figür katmanının pikselleri = tuval (scale 1, origin=target)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
light = np.zeros((H, W), np.float32)
for cx, cy in orbs:
    r = np.hypot(xx - cx, yy - cy)
    light += 1.0 * np.exp(-(r / 7) ** 2) + 0.55 * np.exp(-(r / 22) ** 2) + 0.18 * np.exp(-(r / 60) ** 2)
    light += 0.22 * np.exp(-((r - 62) / 1.6) ** 2)  # kürenin ince kabuğu
colour = np.array([255, 238, 220], np.float32)  # BGR, soluk mavi-beyaz
out = np.clip(np.clip(light, 0, 1)[..., None] * colour, 0, 255).astype(np.uint8)
cv2.imencode('.png', out)[1].tofile('art/katmanlar/umay/09-kureler.png')
print('ok')
