"""Erlik kılıç ışığı: taht katmanının (anahtarlanmamış) kılıç bıçağındaki yeşil pikseller.
GPT'nin düz çubuk ışığı bıçağın sivrilen ucuna ve kenarlarına oturmuyordu."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
K = 2  # upscale'den gelen 2x taht (taht_2x.py): sahnede scale 0.5
raw = cv2.imdecode(np.fromfile(L + '04-taht-2x.png', np.uint8), 1).astype(np.float32) / 255
b, g, r = raw[..., 0], raw[..., 1], raw[..., 2]
box = np.zeros(g.shape, bool); box[365 * K:860 * K, 500 * K:610 * K] = True  # yalnız bıçak
# Anahtar yeşili zemin: upscale onu biraz kaydırdı; büyük yeşil alanlar zemindir, ince bıçak ışığı değil.
screen = ((g - np.maximum(r, b)) > 0.72).astype(np.uint8)
count, labels, stats, _ = cv2.connectedComponentsWithStats(screen, 8)
big = np.isin(labels, [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 20000])
key = cv2.dilate(big.astype(np.uint8), np.ones((5 * K, 5 * K), np.uint8)) > 0
lit = np.clip((g - np.maximum(r, b) - 0.35) / 0.4, 0, 1) * box * ~key
GB = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
# Keskin: rünler ve kenarlar ayrı kalsın diye yalnız ince bir hale (geniş bulanık parıltı yok).
core = GB(lit, 0.5 * K)
glow = 0.25 * GB(lit, 1.5 * K) * 1.5
light = np.clip(0.75 * core + glow, 0, 1)[..., None] * np.array((110, 255, 140), np.float32)
# Keskin rünler: GPT'nin ışık katmanındaki (07-isik.png) rün sütunu, eğimi düzeltilip bıçağın
# ortasına oturtulur (boyalı rünler taht_2x.py'de silindi).
gpt = cv2.imdecode(np.fromfile(L + '07-isik.png', np.uint8), 1).astype(np.float32)
y, x = np.mgrid[0:gpt.shape[0], 0:gpt.shape[1]]
inner = (x > 566 + (y - 405) * 0.034) & (x < 588 + (y - 405) * 0.057) & (y > 340) & (y < 750)
inner |= (y > 340) & (y <= 400) & (x > 563) & (x < 592)  # tepedeki ok
column = gpt * inner[..., None]
src = np.float32([(575, 350), (590, 745)]); dst = np.float32([(560, 392), (562, 772)]) * K
M, _ = cv2.estimateAffinePartial2D(src * 1, dst)
runes = cv2.warpAffine(column, M, (g.shape[1], g.shape[0]), flags=cv2.INTER_CUBIC)
light = np.maximum(light, np.clip(runes, 0, 255))
cv2.imencode('.png', light.astype(np.uint8))[1].tofile(L + '07-isik-kilic-2x.png')
print('ok', float(lit.sum()))
