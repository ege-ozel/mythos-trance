"""ERLİK: I harfine Tengri'ninki gibi halkalı bir nokta koyar (2026-12-14).

Nokta kendi harflerinin renkleriyle 4x boyutta çizilip küçültülür: parlak kenarlı halka, üç
sivri uç, içte kollar. Girdi 05-baslik.png (dokunulmaz), çıktı 05-baslik-noktali.png.
"""
import cv2
import numpy as np

L = 'art/katmanlar/erlik/'
CENTRE = (1062, 558)   # I harfinin ortası, harfin hemen üstü (katman pikseli)
R = 20                 # halka yarıçapı (sahnede ~12 px)
S = 4

art = cv2.imread(L + '05-baslik.png').astype(np.float32)
half = int(R * 2.4)
size = half * 2 * S
c = (size // 2, size // 2)


def mask():
    return np.zeros((size, size), np.uint8)


def p(dx, dy):
    return [c[0] + int(dx * S), c[1] + int(dy * S)]


disc = mask()
cv2.circle(disc, c, R * S, 255, -1, cv2.LINE_AA)
rim = mask()
cv2.circle(rim, c, int((R - 2.5) * S), 255, 4 * S, cv2.LINE_AA)
for tip, a, b in (((0, -R - 9), (-5, -R + 1), (5, -R + 1)),      # üst
                  ((-R - 9, 0), (-R + 1, -5), (-R + 1, 5)),      # sol
                  ((R + 9, 0), (R - 1, -5), (R - 1, 5))):        # sağ
    cv2.fillPoly(rim, [np.array([p(*tip), p(*a), p(*b)])], 255, cv2.LINE_AA)
web = mask()
for end in ((0, -R), (-R, 0), (R, 0), (-11, 14), (11, 14)):
    cv2.line(web, c, p(*end), 255, 2 * S, cv2.LINE_AA)
cv2.circle(web, c, int(7 * S), 255, 2 * S, cv2.LINE_AA)
web &= disc

disc, rim, web = (m.astype(np.float32)[..., None] / 255 for m in (disc, rim, web))
# renkler (BGR): harfin koyu içi, ağ çizgisi, parlak pahlı kenar
dot = disc * np.float32((8, 70, 12))
dot = dot * (1 - web) + web * np.float32((90, 250, 130))
yy = np.linspace(0, 1, size, dtype=np.float32)[:, None, None]
edge = np.float32((215, 255, 232)) * (1 - yy) + np.float32((40, 220, 70)) * yy
dot = dot * (1 - rim) + rim * edge
dot = cv2.resize(dot, (half * 2, half * 2), interpolation=cv2.INTER_AREA)

x0, y0 = CENTRE[0] - half, CENTRE[1] - half
plate = np.zeros_like(art)
plate[y0:y0 + half * 2, x0:x0 + half * 2] = dot
glow = cv2.GaussianBlur(plate, (0, 0), 6) * np.float32((0.3, 1.0, 0.35))
out = np.maximum(art, np.maximum(plate, glow * 0.9))
cv2.imwrite(L + '05-baslik-noktali.png', np.clip(out, 0, 255).astype(np.uint8))
print('ok')
