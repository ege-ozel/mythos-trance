"""GPT'den gelen parça katmanlarını kapağa hizalar ve kapaktaki gerçek renge çeker.

Kullanım (depo kökünden):
  python visualizer/notlar/katman_hizala.py <kapak.png> <girdi.png> <çıktı.png> <zemin: black|green|magenta>

Her bağlı parça için kapaktaki yeri çok ölçekli şablon eşlemesiyle bulunur, ECC (affine) ile inceltilir,
parça oraya çarpıtılır, renk dağılımı (LAB ortalama ve sapma) kapaktaki alana göre eşitlenir.
black: çıktı siyah zeminli RGB (screen blend için). green/magenta: çıktı RGBA (alfa kesilmiş).
"""
import sys
import cv2
import numpy as np

cover_p, in_p, out_p, bg = sys.argv[1:5]
ECC_MIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5  # bunun altı hizalanamamış sayılır, çıkarılır
W, H = 1672, 941
cover = cv2.resize(cv2.imread(cover_p), (W, H), interpolation=cv2.INTER_AREA)
img = cv2.imread(in_p)
if img.shape[1] != W:
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)

b, g, r = [img[..., i].astype(int) for i in range(3)]
if bg == "black":
    mask = (img.max(axis=2) > 36)
elif bg == "green":
    mask = ~((g > 150) & (g - r > 90) & (g - b > 90))
else:
    mask = ~((r > 150) & (b > 150) & (np.minimum(r, b) - g > 90))
mask = mask.astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

merged = cv2.dilate(mask, np.ones((25, 25), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(merged)
cov_g = cv2.cvtColor(cover, cv2.COLOR_BGR2GRAY).astype(np.float32)
cov_lab = cv2.cvtColor(cover, cv2.COLOR_BGR2LAB).astype(np.float32)
out = np.zeros((H, W, 3), np.uint8)
alpha = np.zeros((H, W), np.float32)

for i in range(1, n):
    x, y, w, h, area = stats[i]
    if area < 400:
        continue
    comp_mask = (mask > 0) & (lab == i)
    pad = 6
    x0, y0, x1, y1 = max(x - pad, 0), max(y - pad, 0), min(x + w + pad, W), min(y + h + pad, H)
    patch = img[y0:y1, x0:x1]
    pm = comp_mask[y0:y1, x0:x1].astype(np.uint8)
    pg = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.float32)
    best = (-1, 1.0, x0, y0)
    for s in np.arange(0.6, 1.61, 0.05):
        tw, th = int(patch.shape[1] * s), int(patch.shape[0] * s)
        if tw < 12 or th < 12 or tw >= W or th >= H:
            continue
        tg = cv2.resize(pg, (tw, th))
        tm = cv2.resize(pm, (tw, th), interpolation=cv2.INTER_NEAREST).astype(np.float32)
        if tm.sum() < 50:
            continue
        # arama: parçanın bulunduğu yerin çevresi (±220 px)
        sx0, sy0 = max(x0 - 220, 0), max(y0 - 220, 0)
        sx1, sy1 = min(x1 + 220 + tw, W), min(y1 + 220 + th, H)
        area_img = cov_g[sy0:sy1, sx0:sx1]
        if area_img.shape[0] <= th or area_img.shape[1] <= tw:
            continue
        res = cv2.matchTemplate(area_img, tg, cv2.TM_CCORR_NORMED, mask=tm)
        res[~np.isfinite(res)] = -1
        _, mx, _, loc = cv2.minMaxLoc(res)
        if mx > best[0]:
            best = (mx, s, sx0 + loc[0], sy0 + loc[1])
    sc, s, bx, by = best
    # parçayı bulunan ölçek ve konuma yerleştir
    tw, th = int(patch.shape[1] * s), int(patch.shape[0] * s)
    tp = cv2.resize(patch, (tw, th), interpolation=cv2.INTER_CUBIC)
    tmk = cv2.resize(pm, (tw, th), interpolation=cv2.INTER_NEAREST)
    canvas = np.zeros((H, W, 3), np.uint8)
    cmask = np.zeros((H, W), np.uint8)
    ex, ey = min(bx + tw, W), min(by + th, H)
    canvas[by:ey, bx:ex] = tp[: ey - by, : ex - bx]
    cmask[by:ey, bx:ex] = tmk[: ey - by, : ex - bx]
    # ECC ile ince hizalama (affine)
    try:
        warp = np.eye(2, 3, dtype=np.float32)
        cg = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY).astype(np.float32)
        gm = cv2.dilate(cmask, np.ones((9, 9), np.uint8))
        crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
        cc, warp = cv2.findTransformECC(cov_g, cg, warp, cv2.MOTION_AFFINE, crit, gm, 5)
        canvas = cv2.warpAffine(canvas, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP)
        cmask = cv2.warpAffine(cmask, warp, (W, H), flags=cv2.INTER_NEAREST + cv2.WARP_INVERSE_MAP)
        ecc = cc
    except cv2.error:
        ecc = -1
    if ecc < ECC_MIN:
        print(f"parça {i}: ECC {ecc:.3f} < {ECC_MIN}, atlandı (kapakla uyuşmuyor)")
        continue
    # renk: LAB ortalama/sapma kapaktaki alana göre
    m = cmask > 0
    if m.sum() > 100:
        lab_c = cv2.cvtColor(canvas, cv2.COLOR_BGR2LAB).astype(np.float32)
        for ch in range(3):
            a, c = lab_c[..., ch][m], cov_lab[..., ch][m]
            lab_c[..., ch][m] = (a - a.mean()) / (a.std() + 1e-3) * c.std() + c.mean()
        canvas = cv2.cvtColor(np.clip(lab_c, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    soft = cv2.GaussianBlur(cmask.astype(np.float32), (0, 0), 0.8)
    out = np.where(m[..., None], canvas, out)
    alpha = np.maximum(alpha, soft)
    print(f"parça {i}: kutu {x},{y},{w},{h} ölçek {s:.2f} eşleşme {sc:.3f} ecc {ecc:.3f}")

if bg == "black":
    cv2.imwrite(out_p, out)
else:
    rgba = np.dstack([out, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
    cv2.imwrite(out_p, rgba)
print("yazıldı", out_p)
