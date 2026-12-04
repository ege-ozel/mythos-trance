"""Kızağan'ın balta ve göz ışığı katmanlarını hazırlar.

Balta: GPT yeni figürü (05-kizagan.png) referans alarak göz ve balta ışığını tek görselde
çizdi (08-parlama-gpt.png). Balta tam oturdu; görselin üst kısmındaki (y < 220) eski göz
ışığı silinir, kalan balta ışığı 08-parlama-balta.png olur.

Göz: GPT'nin iki denemesi (08 ve badem biçimli 09-goz-gpt.png) kullanıcıya göre iyi
değildi; figürün kendi gözlerinde yuvarlak kırmızı noktalar var, ışık onlardan kodla
üretilir: her noktada küçük sıcak bir çekirdek ve dar, yuvarlak kırmızı hale (09-goz.png).
Noktalar figürde (822,124) ve (846,125): en kırmızı piksellerin ortası.

İkisi de figürle aynı çerçevede: sahnede figürle aynı ölçek/yer ve `follow: kizagan`.
Kullanım (depo kökünden): python visualizer/notlar/kizagan/parlamalari_ayir.py
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/kizagan/'


def oku(ad):
    return cv2.imdecode(np.fromfile(KAT + ad, np.uint8), cv2.IMREAD_COLOR)


def yaz(ad, im):
    cv2.imencode('.png', im)[1].tofile(KAT + ad)


balta = oku('08-parlama-gpt.png')
balta[:220] = 0
yaz('08-parlama-balta.png', balta)

h, w = balta.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
isik = np.zeros((h, w, 3), np.float32)
for cx, cy in [(822, 124), (846, 125)]:
    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
    cekirdek = np.exp(-d2 / (2 * 1.6 ** 2))  # sıcak, neredeyse beyaz orta
    hale = np.exp(-d2 / (2 * 4.5 ** 2))  # dar kırmızı hale
    isik += cekirdek[..., None] * np.float32([170, 200, 255])  # BGR
    isik += hale[..., None] * np.float32([20, 30, 255])
yaz('09-goz.png', np.clip(isik, 0, 255).astype(np.uint8))
