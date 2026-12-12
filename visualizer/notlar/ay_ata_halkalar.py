"""Ay Ata'nın gök halkalarını döndürülebilir parçalar olarak yeniden çizer; ayın dairesini tamamlar.

Resimdeki halkalar tam eş merkezli değildi ve alt yarıları yoktu: döndürülünce yalpalardı. Burada üç
büyük kuşak ve beş küçük daire tam çember olarak çizilir (her biri sahnede kendi merkezinde `spin`).
`08-hilal-cember.png`: ayın dış çemberine tam oturan ince çizgi; ayla aynı yere konur.
Çalıştır: python visualizer/notlar/ay_ata_halkalar.py
"""
from pathlib import Path

import cv2
import numpy as np

DIR = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ay-ata"
SIZE = (941, 1672)
PAD = 80  # the ring layers reach this far past the canvas: a ring clipped by the edge turns into a cut one
SHARP = 3  # drawn this many times larger, then shrunk: smooth thin lines
CENTRE = (838, 384)  # of the big rings
BANDS = {"ic": (312, 326), "orta": (352, 367), "dis": (425, 441)}
SMALL = ((367, 212, 80), (380, 485, 58), (1108, 210, 86), (1304, 212, 80), (1291, 485, 60))
MOON = (834.4, 427.3)  # centre of the crescent's lower, round edge, fitted to 08-hilal.png
WHITE, BLUE = (255, 232, 215), (255, 170, 70)  # BGR


def at(x, y):
    return int(round(x * SHARP * 16)), int(round(y * SHARP * 16))


def circle(art, centre, radius, level, width=1.0, start=0.0, end=360.0, colour=WHITE):
    cv2.ellipse(art, at(*centre), at(radius, radius), 0, start, end, [c * level for c in colour],
                max(1, int(round(width * SHARP))), cv2.LINE_AA, 4)


def dot(art, x, y, radius, level, colour=WHITE):
    cv2.circle(art, at(x, y), int(radius * SHARP * 16), [c * level for c in colour], -1, cv2.LINE_AA, 4)


def line(art, a, b, level, width=1.0, colour=WHITE):
    cv2.line(art, at(*a), at(*b), [c * level for c in colour], max(1, int(round(width * SHARP))),
             cv2.LINE_AA, 4)


def polar(centre, radius, angle):
    return centre[0] + radius * np.cos(angle), centre[1] + radius * np.sin(angle)


def star(art, x, y, size):
    for dx, dy in ((size, 0), (0, size)):
        line(art, (x - dx, y - dy), (x + dx, y + dy), 0.55, 0.8, BLUE)
    dot(art, x, y, size * 0.32, 1.0, BLUE)
    dot(art, x, y, size * 0.16, 1.0)


def finish(art, name, glow=0.7):
    small = cv2.resize(art, (art.shape[1] // SHARP, art.shape[0] // SHARP), interpolation=cv2.INTER_AREA).astype("f4")
    small += glow * cv2.GaussianBlur(small, (0, 0), 3) + 0.4 * glow * cv2.GaussianBlur(small, (0, 0), 9)
    cv2.imwrite(str(DIR / name), np.clip(small, 0, 255).astype(np.uint8))


def blank(pad=0):
    return np.zeros(((SIZE[0] + 2 * pad) * SHARP, (SIZE[1] + 2 * pad) * SHARP, 3), np.uint8)


def arc(art, centre, radius, level, width, start, end, bead):
    """A part circle whose two ends each carry a bright point, so it never looks cut off."""
    circle(art, centre, radius, level, width, start, end)
    for angle in (start, end):
        x, y = polar(centre, radius, np.radians(angle))
        dot(art, x, y, bead, 1.0)


def band(name, inner, outer, seed):
    rng, art = np.random.default_rng(seed), blank(PAD)
    centre = (CENTRE[0] + PAD, CENTRE[1] + PAD)
    circle(art, centre, inner, 0.55, 1.1)
    circle(art, centre, outer, 0.42, 0.9)
    start = 0.0
    while start < 360:  # a broken third line: the gaps show the turning
        length = rng.uniform(12, 46)
        arc(art, centre, inner + 5, 0.4, 0.8, start, min(start + length, 355), 2.0)
        start += length + rng.uniform(5, 22)
    for radius, step in ((inner, 4.5), (outer, 6.5)):
        angle = rng.uniform(0, step)
        while angle < 360:
            x, y = polar(centre, radius, np.radians(angle))
            if rng.random() < 0.3:
                dot(art, x, y, rng.uniform(1.4, 2.4), 0.85)
            else:
                line(art, polar(centre, radius - 3, np.radians(angle)),
                     polar(centre, radius + 3, np.radians(angle)), 0.4, 0.8)
            angle += step * rng.uniform(0.6, 1.5)
    for k in range(9):
        radius = inner if rng.random() < 0.6 else outer
        star(art, *polar(centre, radius, np.radians(40 * k + rng.uniform(-12, 12))), rng.uniform(7, 13))
    finish(art, f"02-halka-{name}.png")


def medallion(number, x, y, radius):
    art, centre = blank(), (x, y)
    for share, level in ((1.0, 0.6), (0.86, 0.35), (0.68, 0.5), (0.5, 0.35), (0.32, 0.65)):
        circle(art, centre, radius * share, level, 1.0)
    for k in range(48):
        angle = np.radians(7.5 * k)
        line(art, polar(centre, radius * 0.86, angle), polar(centre, radius * (0.96 if k % 6 == 0 else 0.91), angle),
             0.45, 0.8)
    for k in range(8):  # uneven marks, so the turning can be followed
        angle = np.radians(45 * k + 11 * (k % 3))
        dot(art, *polar(centre, radius * 0.68, angle), 2.0, 0.9)
    arc(art, centre, radius * 0.77, 0.6, 2.0, 20, 110, 2.6)
    arc(art, centre, radius * 0.59, 0.5, 1.6, 200, 275, 2.2)
    for k in range(4):
        angle = np.radians(90 * k)
        line(art, polar(centre, radius * 0.2, angle), polar(centre, radius * 1.12, angle), 0.5, 0.9)
        tip = polar(centre, radius, angle)
        corners = [at(*polar(tip, 5, angle + np.radians(90 * i))) for i in range(4)]
        cv2.fillConvexPoly(art, np.array(corners), [c * 0.95 for c in WHITE], cv2.LINE_AA, 4)
    colour = BLUE if number == 3 else WHITE
    dot(art, x, y, radius * 0.13, 0.9, colour)
    dot(art, x, y, radius * 0.07, 1.0)
    finish(art, f"02-daire-{number}.png", 0.9)


def moon_arc():
    """The dark side's rim: from one horn tip to the other, leaving each where the painted edge ends."""
    lit = cv2.imread(str(DIR / "08-hilal.png")).mean(axis=2) > 90
    ys, xs = np.nonzero(lit)
    upper = max((x, y) for x, y in zip(xs, ys) if y < 250)  # rightmost point of the top horn
    top = ys[xs > 1185].min()
    lower = (xs[(ys == top) & (xs > 1185)].mean(), top)  # highest point of the right horn
    ends = [(np.arctan2(y - MOON[1], x - MOON[0]), np.hypot(x - MOON[0], y - MOON[1])) for x, y in (upper, lower)]
    share = np.linspace(0, 1, 200)
    angle = ends[0][0] + (ends[1][0] - ends[0][0]) * share
    radius = ends[0][1] + (ends[1][1] - ends[0][1]) * share * share * (3 - 2 * share)
    art = blank()
    points = np.array([at(*polar(MOON, r, a)) for r, a in zip(radius, angle)])
    cv2.polylines(art, [points], False, [c * 0.75 for c in WHITE], int(1.6 * SHARP), cv2.LINE_AA, 4)
    finish(art, "08-hilal-cember.png", 0.5)


def main():
    for seed, (name, (inner, outer)) in enumerate(BANDS.items()):
        band(name, inner, outer, seed + 4)
    for number, (x, y, radius) in enumerate(SMALL, 1):
        medallion(number, x, y, radius)
    moon_arc()
    print("hazir")


if __name__ == "__main__":
    main()
