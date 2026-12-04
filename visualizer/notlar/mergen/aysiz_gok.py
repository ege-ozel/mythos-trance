"""Gök katmanının küçük ay silinmiş kopyası (01-gok-aysiz.png).

Sol gezegen kendi çizili yüzeyiyle döner; yüzeyi gök resminden okur. Ay resimde gezegenin
önünde olduğu için dönüşte ayın bir kopyası gezegenin üstünde dolaşıyordu. Gök bu kopyayı
kullanır, ay kendi katmanında (01-gok-ay.png, ay_kes.py) üstte durur.

Kullanım (depo kökünden): python visualizer/notlar/mergen/aysiz_gok.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/mergen/'
AY, YARICAP = (235, 420), 25  # ay_kes.py ile aynı

gok = cv2.imdecode(np.fromfile(KAT + '01-gok.png', np.uint8), cv2.IMREAD_COLOR)
maske = np.zeros(gok.shape[:2], np.uint8)
cv2.circle(maske, AY, YARICAP + 4, 255, -1)
cikti = cv2.inpaint(gok, maske, 9, cv2.INPAINT_TELEA)
cv2.imencode('.png', cikti)[1].tofile(KAT + '01-gok-aysiz.png')
print('yazıldı:', KAT + '01-gok-aysiz.png')
