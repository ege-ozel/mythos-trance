"""Erlik gezegeninin taç ışığı: gezegen katmanının parlak yeşil pikselleri, siyah zeminde (screen)."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
im = cv2.imdecode(np.fromfile(L + '01-gezegen.png', np.uint8), -1).astype(np.float32) / 255
seen = im[..., :3] * im[..., 3:4]
lum = seen.max(2)
lit = np.clip((lum - 0.25) / 0.5, 0, 1)  # yalnız tacın parlak damarları
GB = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
core = GB(lit, 1.2)
glow = 0.5 * GB(lit, 6) * 2 + 0.35 * GB(lit, 20) * 4
light = np.clip(0.9 * core + glow, 0, 1)[..., None] * np.array((110, 255, 140), np.float32)  # BGR
cv2.imencode('.png', light.astype(np.uint8))[1].tofile(L + '01-gezegen-isik.png')
print('ok', float(lit.mean()))
