"""Albastı figüründeki yeşil zemin artığını temizler.

GPT figürü (06-albasti-gpt.png) saçın içinde yeşil benekler bırakıyor; anahtarlama
bunları tam silmediği için koyu kırmızı saçta yeşilimsi noktalar kalıyordu. Zemin
(saf yeşil) olmayan ve yeşili belirgin piksellerde yeşil, figürün kırmızı tonuna
(mavi + kırmızı-mavi farkının dörtte biri) indirilir; yeşili kırmızıya eşitlemek
zeytin rengi bıraktığı için. Çıktı: 06-albasti.png.
Kullanım (depo kökünden): python visualizer/notlar/albasti/yesil_temizle.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/albasti/'
im = cv2.imdecode(np.fromfile(KAT + '06-albasti-gpt.png', np.uint8), cv2.IMREAD_COLOR).astype(np.int32)
b, g, r = im[..., 0], im[..., 1], im[..., 2]
zemin = (g - np.maximum(r, b)) > 150
# yeşil, maviden kırmızıya giden yolun %60'ını geçiyorsa leke (ten ve kırmızı saç geçmez)
leke = ~zemin & (g - b > 0.6 * (r - b)) & (g - b > 15)
im[..., 1] = np.where(leke, b + 0.25 * np.maximum(r - b, 0), g)
cv2.imencode('.png', im.astype(np.uint8))[1].tofile(KAT + '06-albasti.png')
print('temizlenen piksel:', int(leke.sum()))
