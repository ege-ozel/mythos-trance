"""Siyah zeminli katmanı kenar karası olmadan RGBA'ya çevirir.

Kullanım: python visualizer/notlar/kenar_temizle.py <girdi.png> <çıktı.png> [daralt_px=2] [alt=25] [ust=85]
Alfa parlaklıktan çıkar, çekirdek daraltılır, kenardaki koyu pikseller en yakın iç pikselin rengiyle değiştirilir
(siyahla karışmış kenar rengi opak katmanda koyu halka yapıyordu).
"""
import sys
import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
er = int(sys.argv[3]) if len(sys.argv) > 3 else 2
lo = float(sys.argv[4]) if len(sys.argv) > 4 else 25
hi = float(sys.argv[5]) if len(sys.argv) > 5 else 85
img = cv2.imread(src, cv2.IMREAD_UNCHANGED)
bgr = img[..., :3]
a_in = img[..., 3].astype(np.float32) / 255 if img.shape[2] == 4 else np.ones(bgr.shape[:2], np.float32)
lum = bgr.max(axis=2).astype(np.float32)
core = ((lum >= hi) & (a_in > 0.9)).astype(np.uint8)
core = cv2.erode(core, np.ones((2 * er + 1, 2 * er + 1), np.uint8))
# çekirdek renklerini dışa yay (ağırlıklı ortalama, birkaç ölçek)
dist = cv2.distanceTransform(1 - core, cv2.DIST_L2, 3)
cf = core.astype(np.float32)
fill = np.zeros_like(bgr, dtype=np.float32)
wsum = np.zeros(core.shape, np.float32)
for sg in (1.5, 3.0, 6.0, 12.0):
    num = cv2.GaussianBlur(bgr.astype(np.float32) * cf[..., None], (0, 0), sg)
    den = cv2.GaussianBlur(cf, (0, 0), sg)
    ok = (den > 0.02) & (wsum == 0)
    fill[ok] = num[ok] / den[ok][:, None]
    wsum[ok] = 1
nearest = fill.astype(np.uint8)
use = (core == 0)
clean = np.where(use[..., None], nearest, bgr)
# alfa: çekirdekte 1, dışa doğru 3 px'te sıfıra
alpha = np.clip(1 - dist / 3.0, 0, 1)
alpha = np.where(core > 0, 1.0, alpha) * a_in
alpha = np.minimum(alpha, np.clip((lum - lo) / (hi - lo) + 0.0, 0, 1) * 0 + 1)
alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 0.7)
cv2.imwrite(dst, np.dstack([clean, (alpha * 255).astype(np.uint8)]))
print("yazıldı", dst)
