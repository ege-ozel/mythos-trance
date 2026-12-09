"""Poseidon item 2: staged trident discharge layers (siyah zemin, screen karışımı).

faz1 = GPT'nin sakin hâli (poseidon-trident-faz1.png), 17-trident-simsek.png'ye ECC ile hizalı
faz2 = faz1 ile orta hâlin (17) karışımı: orta kalınlık
faz3 = 17-trident-simsek.png (varsayılan, değişmez)
faz4 = faz3 + kodla yumuşak parlama (bloom), beyaz çekirdek; GPT'nin zirve hâli çerçeveyi doldurup trident'i kaybettiği için atıldı
Çıktı art/katmanlar/poseidon/: 17a-trident-faz1, 17b-trident-faz2, 17d-trident-faz4
"""
import cv2
import numpy as np

D = "art/katmanlar/poseidon/"
ref = cv2.imread(D + "17-trident-simsek.png").astype(np.float32)
g1 = cv2.imread("art/kaynak/poseidon/poseidon-trident-faz1.png").astype(np.float32)
g1 = cv2.resize(g1, (ref.shape[1], ref.shape[0]))

# hizalama: bulanık parlaklık üzerinde afin ECC
def blur(x):
    return cv2.GaussianBlur(x.max(axis=2), (0, 0), 6)
a, b = blur(ref), blur(g1)
warp = np.eye(2, 3, dtype=np.float32)
cc, warp = cv2.findTransformECC(a, b, warp, cv2.MOTION_AFFINE,
                                (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 9)
print("ECC", round(cc, 3), warp.round(3).tolist())
f1 = cv2.warpAffine(g1, warp, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
mask = cv2.imread('art/kaynak/poseidon/el-solma-maske.png', 0).astype(np.float32) / 255  # poseidon_el_solma.py
mask = cv2.resize(mask, (ref.shape[1], ref.shape[0]))
f1 = np.clip(f1 * 1.5, 0, 255) * mask[..., None]  # ince hâl çok sönük kalıyordu; kazancı sahnede ayarlanır

f2 = np.clip(0.5 * f1 + 0.55 * ref, 0, 255)

core = np.clip((ref.max(axis=2) - 150) * 2.5, 0, 255)[..., None]
bloom = cv2.GaussianBlur(ref, (0, 0), 14) * 1.6 + cv2.GaussianBlur(ref, (0, 0), 4) * 0.6
f4 = np.clip(ref * 1.0 + bloom * 0.85 + core * 0.45, 0, 255)
f4 = np.clip(f4, 0, 255)

for ad, im in (("17a-trident-faz1.png", f1), ("17b-trident-faz2.png", f2), ("17d-trident-faz4.png", f4)):
    cv2.imwrite(D + ad, im.astype(np.uint8))
    print(ad, "ortalama %.1f" % im.mean(), "patlamış %.2f%%" % (100 * (im.max(axis=2) > 250).mean()))
