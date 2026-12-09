"""Poseidon item 3: figürde akan su ışık katmanı (05h-su-akis.png, siyah zemin, screen).

Girdi: art/kaynak/poseidon/figur-siyah-ref.png (kuru figür siyah zeminde) ve GPT'nin aynı figürü koyulaştırıp üstüne
parlak su döktüğü poseidon-su-agir.png (ikinci deneme; ilki poseidon-su-islak2.png zayıf kontrasttı, ilk çizim
poseidon-su-akis.png figürle oturmadı). Hizalama: siluet üzerinde afin ECC. Su = turkuaz ve parlak pikseller
(altın ve ten dışarıda kalır); mızrak başı ve göz bölgesi dışarıda (orada trident ve göz katmanları var).
"""
import cv2
import numpy as np

K = "art/kaynak/poseidon/"
ref = cv2.imread(K + "figur-siyah-ref.png")
g = cv2.imread(K + "poseidon-su-agir.png")
g = cv2.resize(g, (ref.shape[1], ref.shape[0]))
sil = lambda x: cv2.GaussianBlur((x.max(axis=2) > 25).astype(np.float32) * 255, (0, 0), 6)
warp = np.eye(2, 3, dtype=np.float32)
cc, warp = cv2.findTransformECC(sil(ref), sil(g), warp, cv2.MOTION_AFFINE,
                                (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), None, 9)
g = cv2.warpAffine(g, warp, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
print("ECC", round(cc, 3))

f = g.astype(np.float32)
cyan = np.minimum(f[..., 0], f[..., 1]) - f[..., 2]
parlak = f.max(axis=2)
m = np.clip((cyan - 35) / 50, 0, 1) * np.clip((parlak - 70) / 90, 0, 1)
fig = cv2.imread("art/katmanlar/poseidon/05-poseidon-kuru.png", cv2.IMREAD_UNCHANGED)[..., 3]
fig = cv2.resize(fig, (ref.shape[1], ref.shape[0])) > 200
fig = cv2.dilate(fig.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)  # damlalar kenara taşabilir
m *= cv2.GaussianBlur(fig, (0, 0), 2)
m[:250, :720] = 0       # mızrak başı
m[285:345, 785:895] = 0  # gözler ve çevresi
m = cv2.GaussianBlur(m, (0, 0), 0.7)
out = (g.astype(np.float32) * m[..., None] * 1.15).clip(0, 255).astype(np.uint8)
cv2.imwrite("art/katmanlar/poseidon/05h-su-akis.png", out)
print("kapsam %.2f%%" % (100 * (m > 0.3).mean()))
