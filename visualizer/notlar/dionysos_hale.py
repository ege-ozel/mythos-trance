"""Dionysos'un halesini ikiye ayırır: dönen kapalı asma halkası ve açan salkımlar/yapraklar.

Halka, 04-hale.png'deki örgünün temiz parçaları uç uca eklenerek kapatılır.
Her salkım ve yaprak kendi katmanına kesilir; sahne onları sapından büyütür.
Çalıştır: python visualizer/notlar/dionysos_hale.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "dionysos"
CENTRE, RADIUS = (834.4, 318.7), 274.3

# ad: (kutu x0, y0, x1, y1), sapın yeri
PIECES = {
    "uzum-1": ((683, 92, 760, 178), (722, 98)),
    "uzum-2": ((592, 155, 671, 252), (628, 162)),
    "uzum-3": ((564, 309, 638, 408), (590, 316)),
    "uzum-4": ((910, 87, 1008, 208), (958, 94)),
    "uzum-5": ((1009, 189, 1084, 283), (1048, 196)),
    "uzum-6": ((1017, 332, 1093, 431), (1060, 339)),
    "uzum-7": ((508, 374, 548, 435), (524, 377)),
    "uzum-8": ((622, 468, 657, 521), (639, 471)),
    "uzum-9": ((1116, 386, 1149, 450), (1133, 389)),
    "uzum-10": ((1006, 468, 1040, 521), (1023, 471)),
    "yaprak-1": ((782, 54, 878, 143), (830, 60)),
    "yaprak-2": ((946, 27, 1031, 98), (982, 85)),
    "yaprak-3": ((556, 243, 642, 316), (570, 300)),
    "yaprak-4": ((1013, 270, 1101, 343), (1085, 285)),
    "yaprak-5": ((629, 381, 693, 442), (645, 430)),
    "yaprak-6": ((967, 392, 1024, 446), (1015, 435)),
    "yaprak-7": ((584, 452, 628, 497), (620, 460)),
    "yaprak-8": ((1038, 455, 1076, 499), (1045, 462)),
    "yaprak-9": ((1068, 103, 1126, 148), (1075, 137)),
    "yaprak-10": ((640, 55, 683, 93), (672, 85)),
}


# Where the original braid's middle ran along the unrolled strip, one value per quarter degree.
_AT = [0, 130, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 720, 770, 820, 920, 1020,
       1120, 1180, 1220, 1270, 1320, 1439]
_DEEP = [18, 18, 34, 46, 57, 66, 69, 68, 61, 56, 52, 49, 45, 49, 54, 66, 70, 69, 58, 42, 25,
         10, 10]
MIDDLE = np.interp(np.arange(1440), _AT, _DEEP)
CIRCLE = RADIUS - 70 + 58  # the new ring's middle, where most bunches hang


def shift_of(box):
    """How far (x, y) a piece must move so it hangs on the closed ring as it did on the old one."""
    x = (box[0] + box[2]) / 2 - CENTRE[0]
    y = (box[1] + box[3]) / 2 - CENTRE[1]
    angle = np.degrees(np.arctan2(x, -y))
    old = RADIUS - 70 + MIDDLE[int((angle + 180) * 4) % 1440]
    push = CIRCLE - old
    length = np.hypot(x, y)
    return push * x / length, push * y / length


def ring(art):
    """The braid unrolled, straightened, its clean stretches laid round a full circle."""
    angles = np.radians(np.arange(-180, 180, 0.25))
    radii = np.arange(RADIUS - 70, RADIUS + 60)
    xs = (CENTRE[0] + np.outer(radii, np.sin(angles))).astype("f4")
    ys = (CENTRE[1] - np.outer(radii, np.cos(angles))).astype("f4")
    strip = cv2.remap(art, xs, ys, cv2.INTER_CUBIC)
    # Where the braid's middle runs along the unrolled strip.
    middle = MIDDLE
    half = 40
    gx = np.tile(np.arange(1440, dtype="f4"), (2 * half, 1))
    gy = (middle[None, :] + np.arange(-half, half)[:, None]).astype("f4")
    flat = cv2.remap(strip, gx, gy, cv2.INTER_CUBIC)
    rows = np.arange(2 * half) - half
    band = flat * (np.clip((rows + 30) / 9, 0, 1) * np.clip((36 - rows) / 11, 0, 1))[:, None, None]
    clean = [(380, 456), (1010, 1106), (1150, 1226), (880, 950)]
    order, overlap = [0, 1, 2, 3, 1, 0, 3, 2], 22
    total, weight = np.zeros((2 * half, 1440, 3)), np.zeros(1440)
    place = piece = 0
    while place < 1440:
        a, b = clean[order[piece % len(order)]]
        n = b - a
        fade = np.minimum(1, np.minimum((np.arange(n) + 1) / overlap, (n - np.arange(n)) / overlap))
        index = (place + np.arange(n)) % 1440
        total[:, index] += band[:, a:b] * fade[None, :, None]
        weight[index] += fade
        place += n - overlap
        piece += 1
    total /= np.maximum(weight, 1e-3)[None, :, None]
    h, w = art.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype("f4")
    dx, dy = x - CENTRE[0], y - CENTRE[1]
    along = ((np.degrees(np.arctan2(dx, -dy)) + 180) * 4) % 1440
    out = np.hypot(dx, dy) - CIRCLE + half
    closed = np.hstack([total, total[:, :2]]).astype(np.uint8)
    return cv2.remap(closed, along.astype("f4"), out.astype("f4"), cv2.INTER_LINEAR, borderValue=0)


def piece(art, box, name):
    """One bunch or leaf, cut from the gold around it, with a smooth edge."""
    x0, y0, x1, y1 = box
    pad = 12
    crop = art[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
    big = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
    h, s, v = [hsv[..., i].astype(int) for i in range(3)]
    inside = np.zeros(h.shape, bool)
    inside[3 * pad:-3 * pad, 3 * pad:-3 * pad] = True
    if name.startswith("uzum"):
        mask = inside & ((h >= 150) | (h <= 3)) & (s > 110) & (v > 55)
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        # Thin tendrils and dark crumbs go; the round berries stay.
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        # Shaded berries inside the bunch come back.
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37)))
    else:
        start = np.where(inside, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
        start[v < 60] = cv2.GC_BGD
        models = np.zeros((1, 65)), np.zeros((1, 65))
        cv2.setRNGSeed(1)
        cv2.grabCut(big, start, None, *models, 6, cv2.GC_INIT_WITH_MASK)
        mask = np.isin(start, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    mask = (labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    outline, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(mask, outline, -1, 1, -1)
    soft = cv2.GaussianBlur(mask.astype(float) * 255, (0, 0), 2.2)
    soft = cv2.resize(soft, (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_AREA)
    out = np.zeros((*art.shape[:2], 4), np.uint8)
    out[y0 - pad:y1 + pad, x0 - pad:x1 + pad] = np.dstack([crop, soft.astype(np.uint8)])
    move, push = shift_of(box)
    return cv2.warpAffine(out, np.float32([[1, 0, move], [0, 1, push]]), out.shape[1::-1],
                          flags=cv2.INTER_LINEAR)


def main():
    art = cv2.imread(str(DIR / "04-hale.png"))
    # Solid paint, not light: the dark between the strands is see-through, the gold is not.
    braid = ring(art).astype(float)
    cover = np.clip((braid.max(axis=2) - 14) / 70, 0, 1)
    colour = np.clip(braid / np.maximum(np.clip(braid.max(axis=2) / 84, 0, 1), 0.35)[..., None], 0, 255)
    # The braid is the same all the way round, so a turning ring shows nothing: marks it
    # carries make the turn readable (three bright glints, three dim stretches between).
    h, w = cover.shape
    y, x = np.mgrid[0:h, 0:w].astype("f4")
    where = np.degrees(np.arctan2(x - CENTRE[0], -(y - CENTRE[1])))
    share = np.zeros_like(where)
    for k in range(3):
        away = (where - (40 + 120 * k) + 180) % 360 - 180
        share += np.exp(-(away / 16) ** 2)
        away = (where - (100 + 120 * k) + 180) % 360 - 180
        share -= 0.5 * np.exp(-(away / 22) ** 2)
    colour = np.clip(colour * (1 + 0.7 * np.clip(share, -1, 1))[..., None]
                     + 60 * np.clip(share, 0, 1)[..., None], 0, 255)
    cv2.imwrite(str(DIR / "09-hale-halka.png"), np.dstack([colour, cover * 255]).astype(np.uint8))
    for name, (box, _) in PIECES.items():
        cv2.imwrite(str(DIR / f"09-{name}.png"), piece(art, box, name))
    print("hazır")


if __name__ == "__main__":
    main()
