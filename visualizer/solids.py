"""Sky symbols as line objects with three dimensions, morphing flat -> sphere -> polyhedron.

The strokes are the ones symbols.py draws flat. Each frame they are lifted into space, turned
and seen in perspective: a near stroke is bold and takes the symbol's first colour, a far one
is a hairline in the second. The sprite has draw_symbol's layout.
"""
import itertools

import cv2
import numpy as np

from visualizer.symbols import _MARGIN, _Pen, _STROKES, MEDALLIONS, SUPERSAMPLE

_PHI = (1 + 5 ** 0.5) / 2
_WRAP = 0.82 * np.pi  # how far round the sphere the flat symbol's rim reaches


def _cyclic(a: float, b: float) -> list:
    return [p for x, y in itertools.product((-a, a), (-b, b)) for p in ((0, x, y), (x, y, 0), (y, 0, x))]


_CUBE = list(itertools.product((-1, 1), repeat=3))
_OCTA = [tuple(s * (i == k) for i in range(3)) for k in range(3) for s in (-1, 1)]
_ICOSA = _cyclic(1, _PHI)
_DODECA = _CUBE + _cyclic(1 / _PHI, _PHI)
# name -> (corners, face directions): each solid's faces point at its dual's corners
_SOLIDS = {"cube": (_CUBE, _OCTA), "octa": (_OCTA, _CUBE),
           "icosa": (_ICOSA, _DODECA), "dodeca": (_DODECA, _ICOSA)}
SOLIDS = tuple(_SOLIDS)


def _unit(rows) -> np.ndarray:
    rows = np.array(rows, float)
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def _dense(points, step: float = 0.07) -> np.ndarray:
    """A polyline cut fine enough to bend round a sphere."""
    out = [np.array(points[0], float)]
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        count = max(int(np.ceil(np.linalg.norm(b - a) / step)), 1)
        out += [a + (b - a) * k / count for k in range(1, count + 1)]
    return np.array(out)


class _Recorder(_Pen):
    """Keeps the strokes a symbol is made of, instead of painting them."""

    def __init__(self):
        self.strokes = []

    def line(self, points, closed: bool = False, width: int = 0) -> None:
        points = list(points)
        self.strokes.append(_dense(points + points[:1] if closed else points))

    def ring(self, radius: float, x: float = 0.0, y: float = 0.0, filled: bool = False) -> None:
        self.line([(x + radius * np.cos(a), y + radius * np.sin(a))
                   for a in np.linspace(0, 2 * np.pi, 49)[:-1]], closed=True)


class Solid:
    def __init__(self, shape: str, radius: int, solid: str, period: float = 28.0,
                 offset: float = 0.0):
        pen = _Recorder()
        if shape in MEDALLIONS:
            MEDALLIONS[shape](pen)
        else:
            for stroke in _STROKES[shape]:
                pen.line(stroke)
        self._strokes = pen.strokes
        corners, faces = _SOLIDS[solid]
        corners, self._faces = _unit(corners), _unit(faces)
        self._inner = float(np.max(corners[0] @ self._faces.T))  # centre to face
        gaps = np.linalg.norm(corners[:, None] - corners[None], axis=2)
        side = gaps[gaps > 1e-6].min()
        self._edges = [_dense([corners[a], corners[b]], 0.25)
                       for a, b in zip(*np.nonzero(np.triu(np.abs(gaps - side) < 1e-6)))]
        self._reach = radius * SUPERSAMPLE
        self._half = int(np.ceil(_MARGIN * self._reach))
        self._period, self._offset = period, offset

    def weights(self, time: float) -> tuple:
        """How much flat, sphere and polyhedron at `time`: each held, then glided to the next."""
        phase = 3 * ((time / self._period + self._offset) % 1.0)
        here, share = int(phase), float(np.clip((phase % 1.0 - 0.45) / 0.55, 0.0, 1.0))
        share = share * share * (3 - 2 * share)
        out = [0.0, 0.0, 0.0]
        out[here], out[(here + 1) % 3] = 1 - share, share
        return tuple(out)

    def _lift(self, stroke: np.ndarray, weights: tuple) -> np.ndarray:
        r = np.hypot(stroke[:, 0], stroke[:, 1])
        angle = np.arctan2(stroke[:, 1], stroke[:, 0])
        polar = np.clip(r, 0, 1.2) * _WRAP
        ball = np.stack([np.sin(polar) * np.cos(angle), np.sin(polar) * np.sin(angle),
                         np.cos(polar)], axis=1)
        solid = ball * (self._inner / np.max(ball @ self._faces.T, axis=1))[:, None]
        flat = np.column_stack([stroke, np.zeros(len(stroke))])
        return weights[0] * flat + weights[1] * 0.9 * ball + weights[2] * 1.1 * solid

    def draw(self, time: float) -> np.ndarray:
        weights = self.weights(time)
        yaw = 2 * np.pi * (time / 19.0 + self._offset)
        # the flat symbol only rocks, so it never turns into a single line; the solids go round
        yaw = np.arctan2((1 - weights[0]) * np.sin(yaw) + weights[0] * 0.6 * np.sin(yaw),
                         (1 - weights[0]) * np.cos(yaw) + weights[0])
        pitch = 0.45 * np.sin(2 * np.pi * (time / 23.0 + 2 * self._offset))
        cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
        turn = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array(
            [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        core = np.zeros((2 * self._half, 2 * self._half), np.uint8)
        far = np.zeros_like(core)
        lines = [(self._lift(s, weights), 1.0, 1.0) for s in self._strokes]
        if weights[2] > 0.01:  # the solid's own edges, coming up as it forms
            lines += [(edge * 1.1, weights[2], 0.45) for edge in self._edges]
        pieces = []
        for points, light, weight in lines:
            p = points @ turn.T
            seen = 1.0 / (1.0 - 0.28 * p[:, 2])
            screen = np.round((self._half + p[:, :2] * seen[:, None] * self._reach * 0.95) * 16).astype(int)
            near = np.clip((p[:, 2] + 1) / 2, 0, 1)
            pieces += [((near[k] + near[k + 1]) / 2, screen[k], screen[k + 1], light, weight)
                       for k in range(len(p) - 1)]
        for near, a, b, light, weight in sorted(pieces, key=lambda piece: piece[0]):
            value = int(255 * light * (0.35 + 0.65 * near))
            width = max(int(round(weight * (2 + 7 * near ** 2))), 2)
            a, b = (int(a[0]), int(a[1])), (int(b[0]), int(b[1]))
            cv2.line(core, a, b, value, width, cv2.LINE_AA, 4)
            cv2.line(far, a, b, int(value * (1 - near)), width, cv2.LINE_AA, 4)
        small = cv2.resize(core, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA).astype(np.float32)
        halo = 0.45 * cv2.GaussianBlur(small, (0, 0), self._reach / 44) + 0.35 * cv2.GaussianBlur(
            small, (0, 0), self._reach / 22)
        halo = cv2.resize(halo, core.shape[::-1], interpolation=cv2.INTER_LINEAR)
        rows, columns = np.mgrid[0:2 * self._half, 0:2 * self._half] + 0.5 - self._half
        halo *= np.clip((self._half - np.hypot(columns, rows)) / (0.25 * self._half), 0, 1)
        return np.dstack([core, far, core, np.clip(halo, 0, 255).astype(np.uint8)])
