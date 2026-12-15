"""Sky symbols drawn by code: medallions and Old Turkic letters, each a line in a halo.

The medallions are our own drawings in the manner of the kilim band below, not
copies of historical pieces. A sprite is (side, side, 4) uint8: R, G and B hold
the line, A holds the halo around it. The engine colours the halo with the
song's colour.

Shapes are written with their centre at 0, y down, and the symbol's edge at 1.
"""
import cv2
import numpy as np

from visualizer.motif import MOTIFS

SUPERSAMPLE = 3  # sprite pixels per canvas pixel
_LINE = 6  # sprite pixels: over two pixels of a 1080p frame
_HAIR, _BOLD = 2, 8  # the fine pen's thinnest and boldest
_MARGIN = 1.5  # sprite half side, in symbol radii, so that the halo fades out

# Strokes of Old Turkic letters in a -1..1 box, after the Unicode shapes.
_STROKES = {
    "\U00010C1A": [[(.30, -.68), (.30, 1)], [(-.39, -.95), (.30, -.65)],  # K
                   [(-.39, -.41), (.30, -.11)]],
    "\U00010C07": [[(-.37, 1), (-.37, -.95), (.37, -.30), (.37, -.98)]],  # Ö
    "\U00010C45": [[(-.37, -.98), (-.37, 1)],  # T
                   [(-.37, .27), (.37, .02), (.26, .25), (.21, .49), (.24, .75), (.34, 1)]],
    "\U00010C2D": [[(.33, -.98), (.33, 1)], [(-.38, -.59), (.33, -.05)]],  # NG
    "\U00010C3C": [[(0, 1), (0, -.54), (-.30, -.92), (-.56, -.64)],  # R
                   [(0, -.54), (.30, -.92), (.56, -.64)]],
    "\U00010C03": [[(-.26, 1), (-.26, -.95), (.40, -.35)]],  # I
}
LETTERS = "".join(_STROKES)


class _Pen:
    """Draws lines and rings into a square grey picture."""

    def __init__(self, image: np.ndarray, reach: float, fine: bool = False):
        self._image, self._reach, self._fine = image, reach, fine
        self._centre = image.shape[0] / 2

    def _point(self, x: float, y: float) -> tuple:
        """Sixteenths of a pixel for cv2's shifted coordinates."""
        return (int(round((self._centre + x * self._reach) * 16)),
                int(round((self._centre + y * self._reach) * 16)))

    def _nib(self, points, closed: bool, weight: float = 1.0) -> None:
        """A broad nib held at 45 degrees: a stroke swells and thins as it changes direction."""
        points = [np.array(p, float) for p in points]
        if closed:
            points.append(points[0])
        for a, b in zip(points, points[1:]):
            steps = max(int(np.hypot(*(b - a)) / 0.08), 1)
            across = abs(np.sin(np.arctan2(*(b - a)[::-1]) - np.pi / 4))
            width = max(int(round(weight * (_HAIR + (_BOLD - _HAIR) * across ** 2))), 2)
            for k in range(steps):
                ends = [self._point(*(a + (b - a) * (k + j) / steps)) for j in (0, 1)]
                cv2.line(self._image, ends[0], ends[1], 255, width, cv2.LINE_AA, 4)

    def line(self, points, closed: bool = False, width: int = _LINE) -> None:
        if self._fine:
            return self._nib(points, closed)
        pixels = np.array([self._point(x, y) for x, y in points], np.int32)
        cv2.polylines(self._image, [pixels], closed, 255, width, cv2.LINE_AA, 4)

    def ring(self, radius: float, x: float = 0.0, y: float = 0.0, filled: bool = False) -> None:
        if self._fine and not filled:
            circle = [(x + radius * np.cos(a), y + radius * np.sin(a))
                      for a in np.linspace(0, 2 * np.pi, 73)[:-1]]
            self._nib(circle, True)
            if radius > 0.9:  # a hairline echo outside the rim
                cv2.circle(self._image, self._point(x, y), int(round(1.11 * radius * self._reach * 16)),
                           255, 2, cv2.LINE_AA, 4)
            return
        cv2.circle(self._image, self._point(x, y), int(round(radius * self._reach * 16)), 255,
                   -1 if filled else _LINE, cv2.LINE_AA, 4)

    def diamond(self, size: float) -> None:
        self.line([(-size, 0), (0, size), (size, 0), (0, -size)], closed=True)


def _turn(points, degrees: float) -> list:
    a = np.radians(degrees)
    return [(x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)) for x, y in points]


def _petals(pen: _Pen, motif: str, low: float, high: float, inner: float, outer: float,
            width: float) -> None:
    """The upper part of a band motif, four times, pointing outwards.

    The motif's v from `low` to `high` becomes the radius from `inner` to `outer`.
    """
    for path in MOTIFS[motif]():
        if min(v for _, v in path) < low - 1e-6:
            continue
        petal = [(u * width, -(inner + (v - low) / (high - low) * (outer - inner)))
                 for u, v in path]
        for quarter in range(4):
            pen.line(_turn(petal, 90 * quarter))


def _ram_horn(pen: _Pen) -> None:  # koçboynuzu
    _petals(pen, "ram_horn", .18, .95, .24, .96, .36)
    pen.diamond(.14)


def _swirl(pen: _Pen) -> None:  # çarkıfelek
    pen.ring(.96)
    pen.ring(.14)
    arm = [(r * np.cos(1.9 * s), r * np.sin(1.9 * s))
           for s, r in ((s, .14 + .82 * s) for s in np.linspace(0, 1, 24))]
    for k in range(8):
        pen.line(_turn(arm, 45 * k))


def _star(pen: _Pen) -> None:  # sekiz köşeli yıldız
    square = [(-.68, -.68), (.68, -.68), (.68, .68), (-.68, .68)]
    for degrees in (0, 45):
        pen.line(_turn(square, degrees), closed=True)
    pen.ring(.42)
    pen.diamond(.22)


def _eye(pen: _Pen) -> None:  # göz
    for size in (.96, .66, .36):
        pen.diamond(size)
    pen.line([(-.48, -.48), (.48, -.48), (.48, .48), (-.48, .48)], closed=True)
    pen.ring(.08, filled=True)


def _tree(pen: _Pen) -> None:  # hayat ağacı, plainer than on the band so that it stays open
    trunk = [(0, -.18), (0, -.96)]
    branches = [[(-.30, -.60), (-.30, -.44), (.30, -.44), (.30, -.60)],
                [(-.19, -.86), (-.19, -.70), (.19, -.70), (.19, -.86)]]
    for quarter in range(4):
        for path in (trunk, *branches):
            pen.line(_turn(path, 90 * quarter))
    pen.ring(.18)


def _wolf_mouth(pen: _Pen) -> None:  # kurt ağzı
    _petals(pen, "wolf_mouth", 0.0, .92, .24, .94, .36)
    pen.ring(.13)


def _drum(pen: _Pen) -> None:  # davul
    pen.ring(.96)
    pen.ring(.78)
    pen.line([(-.78, 0), (.78, 0)])
    pen.line([(0, -.78), (0, .78)])
    mark = [(.24, .38), (.38, .24), (.52, .38), (.38, .52)]
    for k in range(4):
        pen.line(_turn(mark, 90 * k), closed=True)
    for k in range(12):
        x, y = _turn([(.87, 0)], 30 * k + 15)[0]
        pen.ring(.04, x, y, filled=True)


def _sun(pen: _Pen) -> None:  # güneş
    pen.ring(.50)
    for k in range(16):
        tip = .96 if k % 2 == 0 else .76
        pen.line(_turn([(.50, -.09), (tip, 0), (.50, .09)], 22.5 * k))
    pen.line([(.38 * s * np.cos(11 * s), .38 * s * np.sin(11 * s))
              for s in np.linspace(0, 1, 60)])


def _spiral(pen: _Pen) -> None:  # üçlü sarmal
    pen.ring(.96)
    arm = [(.46 + (.46 - .44 * s) * np.cos(9 * s), (.46 - .44 * s) * np.sin(9 * s))
           for s in np.linspace(0, 1, 60)]
    for k in range(3):
        pen.line(_turn(arm, 120 * k - 90))
        pen.line(_turn([(0, 0), (.46, 0), (.92, 0)], 120 * k - 90))


def _hooks(pen: _Pen) -> None:  # çengelli
    pen.line([(.52 * np.cos(a), .52 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]],
             closed=True)
    for k in range(8):
        pen.line(_turn([(.52, 0), (.92, 0), (.92, .25), (.75, .25), (.75, .12)], 45 * k))
    pen.ring(.20)


MEDALLIONS = {"ram_horn": _ram_horn, "swirl": _swirl, "star": _star, "eye": _eye,
              "tree": _tree, "wolf_mouth": _wolf_mouth, "drum": _drum, "sun": _sun,
              "spiral": _spiral, "hooks": _hooks}


def draw_symbol(shape: str, radius: int, fine: bool = False) -> np.ndarray:
    """The sprite of `shape`, `radius` canvas pixels from its centre to its edge."""
    if shape not in MEDALLIONS and shape not in _STROKES:
        raise ValueError(f"unknown symbol shape '{shape}'")
    reach = radius * SUPERSAMPLE
    half = int(np.ceil(_MARGIN * reach))
    core = np.zeros((2 * half, 2 * half), np.uint8)
    pen = _Pen(core, reach, fine)
    if shape in MEDALLIONS:
        MEDALLIONS[shape](pen)
    else:
        for stroke in _STROKES[shape]:
            # A bare letter needs more weight than a medallion full of lines.
            pen.line([(0.95 * x, 0.95 * y) for x, y in stroke], width=_LINE + 3)
    spread = max(0.09 * reach, 4.0)
    near = cv2.GaussianBlur(core.astype(np.float32), (0, 0), spread)
    far = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 2 * spread)
    halo = np.clip(0.6 * near + 0.5 * far, 0, 255)
    # Nothing may reach the sprite's edge, or a square would show.
    rows, columns = np.mgrid[0:2 * half, 0:2 * half] + 0.5 - half
    halo *= np.clip((half - np.hypot(columns, rows)) / (0.25 * half), 0, 1)
    green = core
    if fine:  # green over red says how far along the two-colour gradient a pixel is: centre 0, rim 1
        green = np.round(core * np.clip(np.hypot(columns, rows) / reach, 0, 1)).astype(np.uint8)
        halo *= 0.7  # less bloom, so thin stays thin
    return np.dstack([core, green, core, np.round(halo)]).astype(np.uint8)


def ring_path(radius: tuple, depth: float, near: bool) -> np.ndarray:
    """One half of a tilted ring seen in perspective, its centre at the sprite's centre, 2 sprite
    pixels a canvas pixel: a line bolder and brighter the nearer it comes."""
    scale, margin = 2, 24
    reach = 1.0 / (1.0 - depth)
    half_w = int(np.ceil(radius[0] * reach * 0.85 + margin)) * scale
    half_h = int(np.ceil(radius[1] * reach + margin)) * scale
    core = np.zeros((2 * half_h, 2 * half_w), np.uint8)
    angles = np.linspace(0, np.pi, 181) + (0 if near else np.pi)
    seen = 1.0 / (1.0 - depth * np.sin(angles))
    x = half_w + radius[0] * scale * np.cos(angles) * seen
    y = half_h + radius[1] * scale * np.sin(angles) * seen
    for k in range(180):
        closeness = (np.sin(angles[k]) + 1) / 2
        cv2.line(core, (int(x[k] * 16), int(y[k] * 16)), (int(x[k + 1] * 16), int(y[k + 1] * 16)),
                 int(90 + 140 * closeness), int(round(1 + 5 * closeness)), cv2.LINE_AA, 4)
    halo = np.clip(1.2 * cv2.GaussianBlur(core.astype(np.float32), (0, 0), 6), 0, 255)
    return np.dstack([core, np.zeros_like(core), core, np.round(halo)]).astype(np.uint8)

