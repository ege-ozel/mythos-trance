"""Erlik: kara gezegeni gökten ayırır (dönsün diye) ve gökteki yerini doldurur."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
g = cv2.imdecode(np.fromfile(L + '01-gok.png', np.uint8), 1)
cx, cy, solid, edge = 1321.5, 249.0, 112, 145
yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]
r = np.hypot(xx - cx, yy - cy)
alpha = np.clip((edge - r) / (edge - solid), 0, 1)
alpha = alpha * alpha * (3 - 2 * alpha)
planet = np.dstack([g, (alpha * 255).astype(np.uint8)])
cv2.imencode('.png', planet)[1].tofile(L + '01-gezegen.png')
hole = (r < edge + 4).astype(np.uint8)
# Gökteki yer: çevredeki gökyüzünden doldur, sonra gezegen katmanı üstüne biner.
filled = cv2.inpaint(g, hole, 9, cv2.INPAINT_TELEA)
cv2.imencode('.png', filled)[1].tofile(L + '01-gok-gezegensiz.png')
print('ok')
