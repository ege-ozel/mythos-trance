"""Poseidon için koddan çıkarılan ışık katmanları (siyah zemin, screen karışımı).

Kullanım: python visualizer/notlar/poseidon_katman.py
Çıktı art/katmanlar/poseidon/: 14-deniz-catlak, 14b-deniz-catlak-sutun, 15-kopuk, 16-mercan-parilti
"""
import cv2
import numpy as np

D = "art/katmanlar/poseidon/"


def yukle(ad):
    im = cv2.imread(D + ad, cv2.IMREAD_UNCHANGED)
    rgb = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB)
    return rgb, im[..., 3] > 200


def ince_cizgi(gri, mask, boy=9, esik=40):
    """Parlak ince çizgiler: gri - açılım (top-hat), nesnenin içinde."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (boy, boy))
    th = cv2.morphologyEx(gri, cv2.MORPH_TOPHAT, k).astype(np.float32)
    ic = cv2.erode(mask.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    th[~ic] = 0
    return np.clip((th - esik) * 5, 0, 255)


def yaz(ad, guc, renk):
    cikti = (guc[..., None] / 255 * np.array(renk, np.float32)).clip(0, 255).astype(np.uint8)
    cv2.imwrite(D + ad, cv2.cvtColor(cikti, cv2.COLOR_RGB2BGR))
    print(ad, "kapsam %.2f%%" % (100 * (guc > 40).mean()))


# tapınak/kayalık: turkuaz ince damarlar
rgb, m = yukle("03-ada.png")
gri = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
yaz("14-deniz-catlak.png", ince_cizgi(gri, m), (120, 255, 240))

# sütunlar: yalnız altın çizgiler
rgb, m = yukle("06-sutunlar.png")
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
altin = ((hsv[..., 0] >= 9) & (hsv[..., 0] <= 29) & (hsv[..., 1] > 90) & (hsv[..., 2] > 150)).astype(np.uint8)
altin = cv2.morphologyEx(altin, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
g = cv2.GaussianBlur(altin.astype(np.float32) * 255, (0, 0), 0.8) * (m > 0)
yaz("14b-deniz-catlak-sutun.png", g, (255, 205, 110))

# dalga köpüğü: parlak ve düşük doygunluklu pikseller
rgb, m = yukle("02-dalga.png")
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
kopuk = ((hsv[..., 1] < 70) & (hsv[..., 2] > 205) & m).astype(np.float32)
kopuk = cv2.GaussianBlur(kopuk * 255, (0, 0), 1.0)
yaz("15-kopuk.png", kopuk, (235, 255, 255))

# mercan uçları: turuncu-kırmızı en parlak kısım
rgb, m = yukle("05b-mercan.png")
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
mer = (((hsv[..., 0] <= 16) | (hsv[..., 0] >= 170)) & (hsv[..., 1] > 95) & (hsv[..., 2] > 140) & m).astype(np.float32)
mer = cv2.GaussianBlur(mer * 255, (0, 0), 1.2)
yaz("16-mercan-parilti.png", mer, (255, 110, 60))

# gök ve deniz parıltısı: tuvaldeki en parlak yerler, kayarak "yanan / sönen" lekeler verir
sky = cv2.cvtColor(cv2.imread(D + "01-gok.png"), cv2.COLOR_BGR2RGB)
hsv = cv2.cvtColor(sky, cv2.COLOR_RGB2HSV)
v = hsv[..., 2].astype(np.float32)
w = np.clip((v - 140) / 80, 0, 1) * np.clip((hsv[..., 1].astype(np.float32) - 40) / 60, 0, 1)
w = cv2.GaussianBlur(w, (0, 0), 1.5)
cv2.imwrite(D + "03-gok-parilti.png", cv2.cvtColor((sky * w[..., None]).astype(np.uint8), cv2.COLOR_RGB2BGR))
print("03-gok-parilti.png", "kapsam %.2f%%" % (100 * (w > 0.3).mean()))

rgb, m = yukle("02-dalga.png")
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
w = ((hsv[..., 0] >= 78) & (hsv[..., 0] <= 100)).astype(np.float32) * np.clip((hsv[..., 2].astype(np.float32) - 150) / 70, 0, 1) * np.clip((hsv[..., 1].astype(np.float32) - 60) / 60, 0, 1) * m
w = cv2.GaussianBlur(w, (0, 0), 1.5)
cv2.imwrite(D + "02b-dalga-parilti.png", cv2.cvtColor((rgb * w[..., None]).astype(np.uint8), cv2.COLOR_RGB2BGR))
print("02b-dalga-parilti.png", "kapsam %.2f%%" % (100 * (w > 0.3).mean()))
