"""Poseidon: mızrak ışığının elin (sol el, izleyici soluna göre) yanında sönmesi.

Eskiden ışık, elin ve asanın tamamına geniş (55 px) sönümle kesiliyordu; ışık elden çok önce bitiyordu.
Şimdi yalnız yumruk ve ön kol derisi kesilir (deri maskesi), kenar kısa (R px) yumuşak sönüyor.
Çıktı: art/kaynak/poseidon/el-solma-maske.png (0 = kes, 255 = ışık serbest), 17-trident-simsek.png, 05c-spiral.png.
Kullanım: python visualizer/notlar/poseidon_el_solma.py [R=18] [--onizleme kare.png]
"""
import sys
import cv2
import numpy as np

R = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else 18.0
K, D = "art/kaynak/poseidon/", "art/katmanlar/poseidon/"
fig = cv2.imread(D + "05-poseidon-kuru.png", cv2.IMREAD_UNCHANGED)
h, w = fig.shape[:2]
hsv = cv2.cvtColor(fig[..., :3], cv2.COLOR_BGR2HSV)
deri = ((hsv[..., 0] >= 3) & (hsv[..., 0] <= 20) & (hsv[..., 1] >= 55) & (hsv[..., 1] <= 200)
        & (hsv[..., 2] >= 70) & (fig[..., 3] > 200))
bolge = np.zeros((h, w), bool)
bolge[225:760, 380:650] = True  # yalnız sol el ve ön kol; yüz, göğüs ve öteki kol değil
deri &= bolge
deri = cv2.morphologyEx(deri.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
deri = cv2.morphologyEx(deri, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(deri)
keep = np.zeros_like(deri)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 1500:
        keep[lab == i] = 1
dist = cv2.distanceTransform((1 - keep).astype(np.uint8), cv2.DIST_L2, 5)
t = np.clip(dist / R, 0, 1)
mult = t * t * (3 - 2 * t)  # smoothstep
cv2.imwrite(K + "el-solma-maske.png", (mult * 255).astype(np.uint8))

for src, dst in (("poseidon-trident-simsek.png", "17-trident-simsek.png"), ("poseidon-spiral.png", "05c-spiral.png")):
    im = cv2.imread(K + src)
    im = cv2.resize(im, (w, h)).astype(np.float32)
    cv2.imwrite(D + dst, (im * mult[..., None]).clip(0, 255).astype(np.uint8))
    print(dst, "tamam")
if "--onizleme" in sys.argv:
    base = cv2.imread("art/kapaklar/yunan/2.Poseidon.png")
    base = cv2.resize(base, (w, h)).astype(np.float32)
    ov = base.copy()
    ov[keep > 0] = ov[keep > 0] * 0.4 + np.array([0, 0, 255]) * 0.6
    cv2.imwrite(sys.argv[sys.argv.index("--onizleme") + 1], ov[150:800, 300:750].astype(np.uint8))
