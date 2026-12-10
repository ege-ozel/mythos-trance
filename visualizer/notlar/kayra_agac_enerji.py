"""Kayra Han tree: moving light only, cut from the 6-version GPT sheet.

Each tile is registered on the painted tree; what a tile has beyond the median of all six is the travelling light.
The sharp painting stays underneath. Run from the repo root: python visualizer/notlar/kayra_agac_enerji.py
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/kayra-han/"
X0, Y0, X1, Y1 = 12, 5, 1657, 595  # crop of 02-agac.png that went to GPT

base = cv2.imread(LAYERS + "02-agac.png")
ref = base[Y0:Y1, X0:X1]
h, w = ref.shape[:2]
sheet = cv2.imread(LAYERS + "02b-agac-sheet.png")
th, tw = sheet.shape[0] / 3, sheet.shape[1] / 2
grey = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 3)
tiles = []
for i in range(6):
    r, c = divmod(i, 2)
    tile = cv2.resize(sheet[int(r * th):int((r + 1) * th), int(c * tw):int((c + 1) * tw)], (w, h),
                      interpolation=cv2.INTER_CUBIC)
    warp = np.eye(2, 3, dtype=np.float32)
    score, warp = cv2.findTransformECC(grey(ref), grey(tile), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    tiles.append(cv2.warpAffine(tile, warp, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype(np.float32))
    print(i + 1, "match", round(float(score), 3))
usual = np.median(np.stack(tiles), axis=0)
for i, tile in enumerate(tiles):
    gain = cv2.cvtColor(tile, cv2.COLOR_BGR2GRAY) - cv2.cvtColor(usual, cv2.COLOR_BGR2GRAY)  # brighter than usual
    gain = cv2.GaussianBlur(np.clip(gain - 6, 0, 255), (0, 0), 1.2) * 1.8
    extra = gain[..., None] * (np.array([140, 214, 255], np.float32) / 255)  # the tree's gold (BGR)
    full = np.zeros((base.shape[0], base.shape[1], 3), np.float32)
    full[Y0:Y1, X0:X1] = extra
    cv2.imwrite(LAYERS + f"02b-f{i + 1}.png", full.clip(0, 255).astype(np.uint8))
