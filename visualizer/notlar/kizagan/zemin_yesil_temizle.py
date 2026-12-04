"""Kızağan zeminindeki dumanın yeşil zeminden aldığı rengi temizler.

GPT dumanı yeşil zeminin üstüne yarı saydam çizdi; anahtarlamadan sonra dumanda yeşil
lekeler kaldı. Düz zemin olmayan (yeşili diğer iki kanalı 150'den az aşan) her pikselde
yeşil, kırmızı ile mavinin ortalamasına indirilir (büyüğüne indirmek dumanı zeytin
rengi bırakıyordu): duman kırmızımsı griye döner, korlar kırmızı kalır.

Sonra toprak kapaktakine yaklaştırılır: GPT onu kahverengi-gri boyamıştı ve kırmızı
sahnede zeytin rengi görünüyordu. Düz zemin dışındaki her pikselde yeşil %30, mavi %20 kısılır.

Kaynak: 04-zemin-gpt.png, çıktı: 04-zemin.png.
Kullanım (depo kökünden): python visualizer/notlar/kizagan/zemin_yesil_temizle.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/kizagan/'
bgr = cv2.imdecode(np.fromfile(KAT + '04-zemin-gpt.png', np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
ust = np.maximum(r, b)
leke = (g > (r + b) / 2) & ((g - ust) < 150)
bgr[..., 1] = np.where(leke, np.minimum(g, (r + b) / 2), g)
toprak = (bgr[..., 1] - np.maximum(bgr[..., 0], bgr[..., 2])) < 150
bgr[..., 1] = np.where(toprak, bgr[..., 1] * 0.7, bgr[..., 1])
bgr[..., 0] = np.where(toprak, bgr[..., 0] * 0.8, bgr[..., 0])
cv2.imencode('.png', bgr.astype(np.uint8))[1].tofile(KAT + '04-zemin.png')
print('düzeltilen piksel:', int(leke.sum()))
