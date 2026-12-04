"""Ay Ata şehrinin ışıklarını (altın pencereler, fenerler, şelaleler) şehir katmanından ayırır.

GPT'nin ayrı çizdiği şehir ışıkları kapaktaki yerlerine uymadı; ışık zaten şehir
katmanında var. Sıcak parlak pikseller pencere/fener, soğuk parlak olanlar şelaledir.
Çıktı siyah zeminli, şehirle aynı tuvalde: 10-sehir-isik.png (sahnede follow: sehir).

Kullanım (depo kökünden): python visualizer/notlar/ay-ata/sehir_isiklari.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/ay-ata/'
SELALE_UST = 835  # şelalelerin başladığı satır

sehir = cv2.imdecode(np.fromfile(KAT + '04-sehir.png', np.uint8), cv2.IMREAD_COLOR)
b, g, r = [sehir[..., i].astype(np.float32) for i in range(3)]
yesil = (g > 150) & (r < 120) & (b < 120)  # şehrin yeşil zemini
parlak = sehir.max(2).astype(np.float32)
sicak = np.clip((r - b - 40) / 60, 0, 1) * np.clip((parlak - 140) / 60, 0, 1)
soguk = np.clip((b - r - 10) / 50, 0, 1) * np.clip((parlak - 170) / 50, 0, 1)
soguk[:SELALE_UST] = 0  # dağlardaki kar parıltısı değil, yalnız şelaleler
oran = np.maximum(sicak, soguk)
oran[yesil] = 0
oran = cv2.GaussianBlur(oran, (0, 0), 0.8)
isik = sehir.astype(np.float32) * oran[..., None]
isik = np.maximum(isik, cv2.GaussianBlur(isik, (0, 0), 6) * 1.5)  # pencerelerin hafif hâlesi
cv2.imencode('.png', np.clip(isik, 0, 255).astype(np.uint8))[1].tofile(KAT + '10-sehir-isik.png')
print('yazıldı:', KAT + '10-sehir-isik.png')
