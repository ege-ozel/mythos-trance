"""Umay: çadırların (yurtların) kapı ve pencerelerindeki sarı ışıktan saçılan parıltı. Siyah zemin, screen."""
import cv2, numpy as np
from visualizer.assets import load_layer
k = load_layer('art/katmanlar/umay/04-manzara.png', 'green').astype(np.float32)
r, g, b, a = (k[..., i] for i in range(4))
lit = ((r > 150) & (g > 100) & (b < 0.6 * g) & (r > b + 60) & (a > 150)).astype(np.float32)
core = cv2.GaussianBlur(lit, (0, 0), 1.2)
glow = 0.45 * cv2.GaussianBlur(lit, (0, 0), 4) * 2 + 0.25 * cv2.GaussianBlur(lit, (0, 0), 14) * 3
light = np.clip(0.9 * core + glow, 0, 1.0)
out = np.clip(light[..., None] * np.array([80, 190, 255], np.float32), 0, 255).astype(np.uint8)  # BGR sıcak sarı
cv2.imencode('.png', out)[1].tofile('art/katmanlar/umay/04-manzara-isik.png')
print('lit px', int(lit.sum()))
