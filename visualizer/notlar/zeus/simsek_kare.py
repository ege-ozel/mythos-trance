"""Zeus living bolts: cut the 10-frame GPT sheets into full-canvas frames.

Each frame is scaled and shifted so its core meets the original bolt at the hand end; a stretch of the original
(anchor) stays fixed there, then blends into the moving body; the glow beyond the hand end is cut.
Run from the repo root: python visualizer/notlar/zeus/simsek_kare.py
Inputs: art/katmanlar/zeus/07c-simsek-on-sheet.png, 05c-simsek-sheet.png, crops visualizer/out/kontrol/zeus-bolt-ref.png, zeus-bolt2-ref.png
(crops: front bolt box 432,258 227x478; upper bolt box 401,0 345x395 of the old bolt layers).
"""
import cv2, numpy as np

ANCHOR = 90   # px of the original kept fixed at the hand end
BLEND = 60    # px over which it blends into the moving body


def core_box(im):
    m = (im.min(2) > 150).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    return st[1 + np.argmax(st[1:, 4])]


def core_x(im, row, band=8):
    ys, xs = np.where((im.min(2) > 150)[max(0, row - band):row + band])
    return xs.mean() if len(xs) else None


def build(sheet, ref_path, prefix, x0, y0, end):
    s = cv2.imread(sheet); H, W = s.shape[:2]
    ref = cv2.imread(ref_path); rh, rw = ref.shape[:2]
    rc = core_box(ref); top, bot = rc[1], rc[1] + rc[3]
    ys = np.arange(rh, dtype=np.float32)[:, None, None]
    if end == "top":
        line = top + ANCHOR + BLEND // 2
        w = np.clip(1 - (ys - (top + ANCHOR)) / BLEND, 0, 1)
    else:
        line = bot - ANCHOR - BLEND // 2
        w = np.clip((ys - (bot - ANCHOR - BLEND)) / BLEND, 0, 1)
    xr = core_x(ref, line)
    cut = (np.clip((np.arange(941, dtype=np.float32)[:, None, None] + 0 - (y0 + top - 22)) / 22, 0, 1) if end == "top"
           else np.clip(((y0 + bot + 12) - np.arange(941, dtype=np.float32)[:, None, None]) / 22, 0, 1))
    tw, th = W / 5, H / 2
    for r in range(2):
        for c in range(5):
            t = s[int(r * th):int((r + 1) * th), int(c * tw):int((c + 1) * tw)]
            x, y, ww, h, _ = core_box(t); k = rc[3] / h
            t2 = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); y, h = int(y * k), int(h * k)
            dy = int(top - y) if end == "top" else int(bot - (y + h))
            o = cv2.warpAffine(t2, np.float32([[1, 0, 0], [0, 1, dy]]), (rw, rh), flags=cv2.INTER_CUBIC)
            xt = core_x(o, line); dx = 0 if xt is None else int(round(xr - xt))
            o = cv2.warpAffine(o, np.float32([[1, 0, dx], [0, 1, 0]]), (rw, rh), flags=cv2.INTER_CUBIC).astype(np.float32)
            o = o * (1 - w) + ref.astype(np.float32) * w
            f = np.zeros((941, 1672, 3), np.float32); f[y0:y0 + rh, x0:x0 + rw] = o
            cv2.imwrite(f"art/katmanlar/zeus/{prefix}-f{r * 5 + c + 1:02d}.png", (f * cut).clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    build("art/katmanlar/zeus/07c-simsek-on-sheet.png", "visualizer/out/kontrol/zeus-bolt-ref.png", "07c", 432, 258, "top")
    build("art/katmanlar/zeus/05c-simsek-sheet.png", "visualizer/out/kontrol/zeus-bolt2-ref.png", "05c", 401, 0, "bottom")
