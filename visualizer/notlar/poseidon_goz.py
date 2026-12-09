"""Poseidon item 4: göz ışığı katmanı (05i-goz.png, siyah zemin, screen), yalnız ışık; figüre nabız yok.
Göz merkezleri kapak koordinatında: (818, 314) ve (859, 316) (izleyici soluna göre sol göz önce)."""
import cv2
import numpy as np

H, W = 941, 1671
EYES = [(818, 314), (859, 316)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
core = np.zeros((H, W), np.float32)
for cx, cy in EYES:
    d = np.hypot(xx - cx, yy - cy)
    core = np.maximum(core, np.clip((9 - d) / 4, 0, 1))
glow = (cv2.GaussianBlur(core, (0, 0), 5) * 0.9 + cv2.GaussianBlur(core, (0, 0), 14) * 0.7
        + cv2.GaussianBlur(core, (0, 0), 34) * 0.35)
streak = cv2.GaussianBlur(core, (0, 0), sigmaX=30, sigmaY=2.5) * 0.5  # ince yatay parlama
g = np.clip(glow + streak, 0, 1)
cyan = np.array([255, 245, 110], np.float32)  # BGR
beyaz = np.array([255, 255, 255], np.float32)
t = np.clip((g - 0.55) / 0.45, 0, 1)[..., None]
out = (g[..., None] * (cyan * (1 - t) + beyaz * t)).clip(0, 255).astype(np.uint8)
cv2.imwrite("art/katmanlar/poseidon/05i-goz.png", out)
print("tamam")
