"""Erlik: kale pencerelerinden saçılan ışık katmanı (siyah zemin, screen ile biner)."""
import cv2, numpy as np
from visualizer.assets import load_layer
L = 'art/katmanlar/erlik/'
k = load_layer(L + '02-kale.png', 'green').astype(np.float32)
a = k[..., 3]
holes = (a < 100).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(holes, connectivity=4)
win = np.zeros(a.shape, np.float32)
for i in range(1, n):
    x, y, w, h, area = st[i]
    inside = x > 0 and y > 0 and x + w < a.shape[1] and y + h < a.shape[0]
    if inside and 90 < area < 4000 and h >= 1.3 * w and 300 < cen[i][1] < 600:
        win[lab == i] = 1
lit = (k[..., 0] > 120) & (k[..., 1] > 100) & (k[..., 2] < 60) & (a > 150)  # sarı yanan pencereler
win = lit.astype(np.float32)  # yalnız kapakta zaten yanan sarı pencereler; boşluklar iblislerin arkasında leke yapıyordu
colour = np.array([90, 235, 255], np.float32)  # BGR: sarımsı yeşil ışık
core = cv2.GaussianBlur(win, (0, 0), 1.2)
glow = 0.6 * cv2.GaussianBlur(win, (0, 0), 5) * 2 + 0.4 * cv2.GaussianBlur(win, (0, 0), 16) * 5
light = np.clip(0.9 * core + glow, 0, 1.0)
out = np.clip(light[..., None] * colour, 0, 255).astype(np.uint8)
cv2.imencode('.png', out)[1].tofile(L + '02-kale-isik.png')
print('windows px', int(win.sum()))
