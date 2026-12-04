"""Asena kurdunun yeşil zemine taşan mavi ışığını temizler.

GPT kurdun tüy ucundaki mavi ışığı yeşil zeminin üstüne boyadı; karışım camgöbeği oldu ve
anahtarlama bunu katı renk sanıp kurdun sırtında camgöbeği bir hale bıraktı. Mavisi güçlü
(B > 120) ve yeşili kırmızıyı belirgin aşan pikseller kapaktaki açık mavi ışık rengine
(R = 0,55·B, G = 0,75·B) çekilir: camgöbeği açık maviye döner, düz yeşil zemin (B≈0)
değişmez. Yalnız zemine 15 pikselden yakın kenar şeridine dokunulur; kurdun içindeki mavi
runlar kendi renginde kalır.

Kaynak: 06-asena-gpt.png (GPT'nin verdiği), çıktı: 06-asena.png.
Kullanım (depo kökünden): python visualizer/notlar/asena/kurt_yesil_temizle.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/asena/'
bgr = cv2.imdecode(np.fromfile(KAT + '06-asena-gpt.png', np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
zemin = ((g - np.maximum(r, b)) > 150).astype(np.uint8)
kenar = cv2.dilate(zemin, np.ones((31, 31), np.uint8)) > 0
tasan = kenar & (b > 120) & (g > r + 40)
bgr[..., 1] = np.where(tasan, 0.75 * b, g)
bgr[..., 2] = np.where(tasan, np.maximum(r, 0.55 * b), r)
cv2.imencode('.png', np.clip(bgr, 0, 255).astype(np.uint8))[1].tofile(KAT + '06-asena.png')
print('düzeltilen piksel:', int(tasan.sum()))
