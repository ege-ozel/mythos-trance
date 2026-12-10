"""Kizagan axe glow: cut the 6-version GPT sheet into frames registered on the painted blade.

Run from the repo root: python visualizer/notlar/kizagan_balta_kare.py
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/kizagan/"
X0, Y0, X1, Y1 = 958, 205, 1323, 614  # crop of 08-parlama-balta.png that went to GPT

base = cv2.imread(LAYERS + "08-parlama-balta.png")
ref = base[Y0:Y1, X0:X1]
h, w = ref.shape[:2]
sheet = cv2.imread(LAYERS + "08b-balta-sheet.png")
th, tw = sheet.shape[0] / 2, sheet.shape[1] / 3
grey = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 2)
for i in range(6):
    r, c = divmod(i, 3)
    tile = cv2.resize(sheet[int(r * th):int((r + 1) * th), int(c * tw):int((c + 1) * tw)], (w, h),
                      interpolation=cv2.INTER_CUBIC)
    warp = np.eye(2, 3, dtype=np.float32)
    score, warp = cv2.findTransformECC(grey(ref), grey(tile), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    fitted = cv2.warpAffine(tile, warp, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    full = np.zeros_like(base)
    full[Y0:Y1, X0:X1] = fitted
    cv2.imwrite(LAYERS + f"08b-f{i + 1}.png", full)
    print(i + 1, "match", round(float(score), 3), np.round(warp, 3).tolist())
