"""Sol gezegenin önündeki küçük ayı gök katmanından ayrı bir katmana keser.

Gezegen efekti (`planets`) gezegen diskinin içini döndürür; ay diskin önünde durduğu için
onunla birlikte bulanıklaşıyordu. Ay kendi katmanında (gökle aynı yer, `follow: gok`)
gezegenin üstünde kalır. Çıktı RGBA: 01-gok-ay.png.

Kullanım (depo kökünden): python visualizer/notlar/mergen/ay_kes.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/mergen/'
AY, YARICAP = (235, 420), 25  # gök katmanında ayın merkezi ve yarıçapı

gok = cv2.imdecode(np.fromfile(KAT + '01-gok.png', np.uint8), cv2.IMREAD_COLOR)
h, w = gok.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
uzaklik = np.hypot(xx - AY[0], yy - AY[1])
alfa = np.clip((YARICAP + 2 - uzaklik) / 3, 0, 1)  # yumuşak kenar
cikti = np.dstack([gok, (alfa * 255).astype(np.uint8)])
cv2.imencode('.png', cikti)[1].tofile(KAT + '01-gok-ay.png')
print('yazıldı:', KAT + '01-gok-ay.png')
