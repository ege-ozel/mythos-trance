"""Galaksinin üstündeki yıldızları galaksiden ayırır; galaksi dönerken yıldızlar yerinde kalır.

Galaksi efekti (`galaxy`) diskteki her şeyi döndürür; yıldızlar da dönünce galaksi dönen bir
etiket gibi duruyordu. Galaksi bölgesindeki iri, parlak ön plan yıldızları bulunur:
- 01-gok-yildizsiz.png: yıldızları silinmiş gök (gök katmanı bunu kullanır, galaksi bununla döner),
- 01-gok-yildiz.png: yalnız o yıldızların ışığı, siyah zeminde (sahnede screen, `follow: gok`, sabit).

Kullanım (depo kökünden): python visualizer/notlar/tulpar/galaksi_yildizlari.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/tulpar/'
MERKEZ, YARICAP = (296, 476), 235  # galaksi efektinin diski

gok = cv2.imdecode(np.fromfile(KAT + '01-gok.png', np.uint8), cv2.IMREAD_COLOR)
h, w = gok.shape[:2]
parlak = gok.max(2)
tepe = cv2.morphologyEx(parlak, cv2.MORPH_TOPHAT, np.ones((15, 15), np.uint8))  # parlak noktalar
yy, xx = np.mgrid[0:h, 0:w]
bolge = np.hypot(xx - MERKEZ[0], yy - MERKEZ[1]) < YARICAP
# Yalnız iri ön plan yıldızları (kolların küçük yıldızları galaksiyle döner)
yildiz = ((tepe > 170) & bolge).astype(np.uint8)
yildiz = cv2.dilate(yildiz, np.ones((5, 5), np.uint8))
silinmis = cv2.inpaint(gok, yildiz * 255, 4, cv2.INPAINT_TELEA)
alfa = cv2.GaussianBlur(yildiz.astype(np.float32), (0, 0), 0.8)
alfa = np.clip(alfa * 1.6, 0, 1)
cv2.imencode('.png', silinmis)[1].tofile(KAT + '01-gok-yildizsiz.png')
# Siyah zeminde yalnız ışık: sahnede screen ile eklenir, gökün parlamasını örtmez.
isik = np.clip(gok.astype(np.float32) - silinmis.astype(np.float32), 0, 255) * alfa[..., None]
cv2.imencode('.png', isik.astype(np.uint8))[1].tofile(KAT + '01-gok-yildiz.png')
print('yıldız pikseli:', int(yildiz.sum()))
