"""Ulgen: cut the two 6-version lightning sheets into frames, pinned at each side's star node.

Run from the repo root: python visualizer/notlar/ulgen_simsek_kare.py
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/ulgen/"
SIDES = (  # layer, sheet, frame prefix, crop sent to GPT (x0, y0, x1, y1), star node in that crop
    ("04-simsek-sol.png", "04b-simsek-sol-sheet.png", "04b", (30, 9, 756, 791), (200, 333)),
    ("05-simsek-sag.png", "05b-simsek-sag-sheet.png", "05b", (890, 33, 1654, 786), (555, 314)),
)


def node(grey, near, reach):
    """The brightest knot of light within `reach` pixels of `near`."""
    soft = cv2.GaussianBlur(grey.astype(np.float32), (0, 0), 5)
    yy, xx = np.mgrid[0:grey.shape[0], 0:grey.shape[1]]
    soft[np.hypot(xx - near[0], yy - near[1]) > reach] = 0
    y, x = np.unravel_index(np.argmax(soft), soft.shape)
    return x, y


for layer, sheet_name, prefix, (x0, y0, x1, y1), star in SIDES:
    base = cv2.imread(LAYERS + layer)
    ref = base[y0:y1, x0:x1]
    h, w = ref.shape[:2]
    sheet = cv2.imread(LAYERS + sheet_name)
    th, tw = sheet.shape[0] / 2, sheet.shape[1] / 3
    want = node(ref.max(2), star, 25)
    for i in range(6):
        r, c = divmod(i, 3)
        tile = cv2.resize(sheet[int(r * th):int((r + 1) * th), int(c * tw):int((c + 1) * tw)], (w, h),
                          interpolation=cv2.INTER_CUBIC)
        found = node(tile.max(2), want, 60)
        # first slide the star node into place, then fit scale and tilt so the loop and tips line up too
        warp = np.float32([[1, 0, found[0] - want[0]], [0, 1, found[1] - want[1]]])
        blur = lambda g: cv2.GaussianBlur(g.astype(np.float32) / 255, (0, 0), 7)
        score, warp = cv2.findTransformECC(blur(ref.max(2)), blur(tile.max(2)), warp, cv2.MOTION_AFFINE,
                                           (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
        fitted = cv2.warpAffine(tile, warp, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
        fx, fy = node(fitted.max(2), want, 30)  # the node itself stays exactly put
        fitted = cv2.warpAffine(fitted, np.float32([[1, 0, want[0] - fx], [0, 1, want[1] - fy]]), (w, h))
        full = np.zeros_like(base)
        full[y0:y1, x0:x1] = fitted
        cv2.imwrite(LAYERS + f"{prefix}-f{i + 1}.png", full)
        print(prefix, i + 1, "match", round(float(score), 3))
