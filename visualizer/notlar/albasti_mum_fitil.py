"""Albasti candles: the fire layers keep only the flames, each seated on the wick of the candle painted in the temple.

The fire paintings also drew dim red candle bodies that did not line up with the temple's candles; they are removed.
Run from the repo root: python visualizer/notlar/albasti_mum_fitil.py  (reads art/kaynak/albasti/mum-govdeli/)
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/albasti/"
SOURCE = "art/kaynak/albasti/mum-govdeli/"
RIGHT = ["05b-ates-sag", "05c-ates-sag-v2", "05d-f2", "05d-f3", "05d-f4", "05d-f5", "05d-f6"]
LEFT = ["05-ates", "05e-f2", "05e-f3", "05e-f4", "05e-f5", "05e-f6"]
# wick of each candle in 04-tapinak.png (canvas pixels), and roughly where the fire paintings put its flame
WICKS = {"right": [((1584, 614), (1574, 616)), ((1474, 657), (1474, 663)), ((1538, 714), (1533, 713)),
                   ((1492, 734), (1490, 733))],
         "left": [((109, 711), (112, 737)), ((140, 738), (144, 739))]}


def flame_base(a, near):
    """Centre x and lowest row of the bright flame closest to `near`."""
    m = ((a[..., 2] > 220) & (a[..., 1] > 110)).astype(np.uint8)
    window = np.zeros_like(m)
    window[near[1] - 45:near[1] + 15, near[0] - 16:near[0] + 17] = 1
    n, _, st, c = cv2.connectedComponentsWithStats(m & window)
    if n < 2:
        return near
    i = 1 + int(np.argmax(st[1:, 4]))
    return int(round(c[i][0])), int(st[i][1] + st[i][3])


def box(x, y, half, up, down):
    m = np.zeros((941, 1672), np.float32)
    m[y - up:y + down, x - half:x + half] = 1
    return cv2.GaussianBlur(m, (0, 0), 3)[..., None]


rows = np.arange(941, dtype=np.float32)[:, None, None]
for side, names in (("right", RIGHT), ("left", LEFT)):
    for name in names:
        src = cv2.imread(SOURCE + name + ".png")
        out = src.astype(np.float32)
        flames = []
        for (wx, wy), near in WICKS[side]:
            fx, fy = flame_base(src, near)
            moved = cv2.warpAffine(src, np.float32([[1, 0, wx - fx], [0, 1, wy + 2 - fy]]), (1672, 941),
                                   flags=cv2.INTER_LINEAR).astype(np.float32)
            above = np.clip((wy + 4 - rows) / 5, 0, 1)  # nothing below the wick: the temple paints the candle
            flames.append(moved * above * box(wx, wy, 15, 52, 8))
            out *= 1 - box(fx, fy, 19, 52, 50)  # take the old candle (flame and red body) out
        for flame in flames:
            out = np.maximum(out, flame)
        cv2.imwrite(LAYERS + name + ".png", out.clip(0, 255).astype(np.uint8))
