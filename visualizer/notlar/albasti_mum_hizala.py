"""Albasti right candles: same body and same wick point in every fire version, only the flame shape changes.

Run from the repo root: python visualizer/notlar/albasti_mum_hizala.py
Reads the untouched versions from art/kaynak/albasti/ates-sag-mum-onceki/ and rewrites them in art/katmanlar/albasti/.
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/albasti/"
SOURCE = "art/kaynak/albasti/ates-sag-mum-onceki/"
VERSIONS = ["05c-ates-sag-v2", "05d-f2", "05d-f3", "05d-f4", "05d-f5", "05d-f6"]


def flames(a):
    m = ((a[..., 2] > 220) & (a[..., 1] > 120)).astype(np.uint8)
    m[:560] = 0; m[780:] = 0; m[:, :1455] = 0
    n, _, st, c = cv2.connectedComponentsWithStats(m)
    return [(int(c[i][0]), int(st[i][1] + st[i][3])) for i in range(1, n) if st[i][4] > 8]


def box(x, y, half=20, up=52, down=48):
    m = np.zeros((941, 1672), np.float32)
    m[y - up:y + down, x - half:x + half] = 1
    return cv2.GaussianBlur(m, (0, 0), 3)[..., None]


ref = cv2.imread(LAYERS + "05b-ates-sag.png").astype(np.float32)
anchors = flames(ref.astype(np.uint8))
rows = np.arange(941, dtype=np.float32)[:, None, None]
for name in VERSIONS:
    var = cv2.imread(SOURCE + name + ".png")
    found = flames(var)
    out = var.astype(np.float32)
    patches = []
    for ax, ay in anchors:
        vx, vy = min(found, key=lambda p: (p[0] - ax) ** 2 + (p[1] - ay) ** 2)
        moved = cv2.warpAffine(var, np.float32([[1, 0, ax - vx], [0, 1, ay - vy]]), (1672, 941),
                               flags=cv2.INTER_LINEAR).astype(np.float32)
        body = np.clip((rows - (ay - 5)) / 6, 0, 1)  # 0 = this version's flame, 1 = the original candle
        patches.append((box(ax, ay), moved * (1 - body) + ref * body))
        out *= 1 - box(vx, vy)  # take the candle out where this version had it
    for m, patch in patches:
        out = out * (1 - m) + patch * m
    cv2.imwrite(LAYERS + name + ".png", out.clip(0, 255).astype(np.uint8))
    print(name, "candles moved by", [(ax - min(found, key=lambda p: (p[0] - ax) ** 2 + (p[1] - ay) ** 2)[0]) for ax, ay in anchors])
