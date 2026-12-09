"""Poseidon 5-8. maddeleri: sag bulut, sis/serpinti, hale isinlari, girdap. Hepsi kodla uretilir (siyah zemin, screen).

Kullanim: python visualizer/notlar/poseidon_guc.py
Cikti: art/katmanlar/poseidon/18b-bulutlar-sag.png, 20-sis.png, 21-isinlar.png, 22-girdap.png
"""
import cv2
import numpy as np

D = "art/katmanlar/poseidon/"
W, H = 1672, 941
rng = np.random.default_rng(7)


def save(name, a):
    cv2.imwrite(D + name, np.clip(a, 0, 255).astype(np.uint8))


def noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    n = r.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


# 5. sag bulut: eski bulutun sag yarisi, 1.3x buyuk ve sag ust kosede (derinlik), ortada yumusak sonum
b = cv2.imread(D + "18-bulutlar.png")
M = np.float32([[1.3, 0, W - 1.3 * W], [0, 1.3, 0]])
big = cv2.warpAffine(b, M, (W, H))
xx = np.arange(W, dtype=np.float32)[None, :, None]
mask = np.clip((xx - 900) / 300, 0, 1)
big = big.astype(np.float32) * mask * 1.1
save("18b-bulutlar-sag.png", big)

# 6. sis ve serpinti: ada onunde, dusey uzayan sis + ince damlalar (iki yan, figurun arkasinda degil onunde)
n1 = noise(H, W, 90, 1) * 0.6 + noise(H, W, 30, 2) * 0.4
n1 = cv2.resize(cv2.resize(n1, (W // 6, H)), (W, H))  # yatay bulaniklik: dusey akis
sis = np.clip((n1 - 0.48) * 3.0, 0, 1)
yy = np.arange(H, dtype=np.float32)[:, None]
dikey = np.clip((yy - 300) / 250, 0, 1) * np.clip((900 - yy) / 120, 0, 1)
xm = np.arange(W, dtype=np.float32)[None, :]
yan = np.clip(np.abs(xm - 836) / 520, 0, 1) ** 1.5  # ortada (figur) az
sis = sis * dikey * yan
damla = np.zeros((H, W), np.float32)
for _ in range(900):
    x = rng.integers(0, W)
    y = rng.integers(250, 880)
    if abs(x - 836) < 330 and y < 700:
        continue
    L = int(rng.integers(6, 22))
    cv2.line(damla, (x, y), (x, y + L), float(rng.uniform(0.5, 1.0)), 1, cv2.LINE_AA)
damla = cv2.GaussianBlur(damla, (0, 0), 0.8)
tone = np.array([255, 245, 215], np.float32)  # BGR: soguk beyaz-turkuaz
sis_img = (sis[..., None] * 0.55 + damla[..., None] * 0.9) * tone
save("20-sis.png", sis_img)

# 7. hale isinlari: halenin merkezinden (830,426) yukari/yana yelpaze, ince sivri isinlar
img = np.zeros((H, W), np.float32)
cx, cy = 830, 426
for i in range(54):
    ang = np.radians(-180 + (i + rng.uniform(-0.3, 0.3)) * 360 / 54)
    genis = np.radians(rng.uniform(0.35, 1.0))
    uzun = rng.uniform(300, 420)
    pts = np.array([[cx, cy],
                    [cx + uzun * np.cos(ang - genis), cy + uzun * np.sin(ang - genis)],
                    [cx + uzun * np.cos(ang + genis), cy + uzun * np.sin(ang + genis)]], np.int32)
    ray = np.zeros((H, W), np.float32)
    cv2.fillConvexPoly(ray, pts, float(rng.uniform(0.5, 1.0)), cv2.LINE_AA)
    img += ray
dist = np.hypot(xm - cx, yy - cy)
img = img * np.clip((dist - 150) / 80, 0, 1) * np.clip((415 - dist) / 200, 0, 1) ** 1.2  # donerken goruntu kenarina varmasin  # halenin icinde yok, uzakta soner
img = cv2.GaussianBlur(img, (0, 0), 3.0)
ton = np.array([255, 250, 200], np.float32)
save("21-isinlar.png", img[..., None] * ton * 0.9)

# 8. girdap: yassi (elips) sarmal kollar, alt sirit ornamentinin arkasinda; motor tilt ile elips boyunca doner
gw, gh = 1500, 150
gx, gy = np.meshgrid(np.arange(gw, dtype=np.float32) - gw / 2, (np.arange(gh, dtype=np.float32) - gh / 2) * (gw / gh))
r = np.hypot(gx, gy)
th = np.arctan2(gy, gx)
kol = 0.5 + 0.5 * np.cos(4 * th - 0.012 * r)
kol = np.clip((kol - 0.55) * 3, 0, 1)
dalga = 0.6 + 0.4 * noise(gh, gw, 12, 5)
g = kol * dalga * np.clip(1 - r / (gw / 2), 0, 1) ** 0.8 * np.clip(r / 120, 0, 1)
tonG = np.array([255, 225, 120], np.float32)
girdap = np.zeros((H, W, 3), np.float32)
y0, x0 = 862 - gh // 2, 836 - gw // 2  # merkez (836,862); x0 negatif -> kenardan kirp
sx0 = max(-x0, 0)
girdap[y0:y0 + gh, max(x0, 0):max(x0, 0) + (gw - sx0)] = (g[..., None] * tonG)[:, sx0:gw - max(x0 + gw - W, 0)]
save("22-girdap.png", girdap)
print("tamam")
