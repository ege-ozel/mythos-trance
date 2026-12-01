"""The drawn band along the bottom: kilim motifs mirrored from the bead.

Sizes are written for a 1920 wide picture. A motif is a list of paths in a cell
whose u runs -1..1 across and whose v runs -1..1 up.
"""
import cv2
import numpy as np

from visualizer.audio import AudioFeatures, gate
from visualizer.colours import ColourClock, Section, loud_kicks, smooth

_HALF = 44.0  # half height of the band
_GAP, _CELL = 54.0, 162.0  # clear space at the bead, width of one motif's cell
_LAG = 1.25  # a cell's last line is drawn this many cells after its first begins
_ABOVE = 102.0  # the band's picture starts this far above the bead
_DRAW_BARS, _FADE_BARS, _RETRACT_BARS = 4, 1, 8
_COMPLETE_EARLY = 0.1  # seconds before a section's first kick
_PULSE_LIFE, _PULSE_SPEED, _PULSE_WIDTH = 0.8, 1250.0, 48.0
_DIM = 0.45
_SHADE = 6  # colours this close are drawn in one call
_NEON, _HOT = 1.0, 0.1  # how fully a pulse takes its colour; white at its very peak
_LINK_LIGHT = 0.82  # the lines between motifs sit a little back


def drawing(sections: list[Section], time: float) -> tuple[float, float, bool]:
    """(share of the lines drawn, their light 0..1, whether the pen is moving)."""
    if not sections:
        return 0.0, 0.0, False
    previous = None
    for section in sections:
        end = section.start - _COMPLETE_EARLY
        begin = max(end - _DRAW_BARS * section.bar, 0.0)
        fade = 0.0
        if previous is not None:
            # The finished motif goes dark first; a short break shortens both.
            gap = section.start - previous.end
            fade = min(_FADE_BARS * section.bar, gap / 2)
            begin = max(begin, previous.end + fade)
        if time < end:
            if time >= begin:
                return (time - begin) / (end - begin), 1.0, True
            if previous is None:
                return 0.0, 0.0, False
            if time >= begin - fade:
                return 1.0, 1.0 - (time - (begin - fade)) / fade, False
            return 1.0, 1.0, False
        previous = section
    share = 1.0 - max(time - previous.end, 0.0) / (_RETRACT_BARS * previous.bar)
    if share <= 0.0:
        return 0.0, 0.0, False
    return share, 1.0, False


def _mirrored(path: list, x: bool = True, y: bool = True) -> list:
    out = [path]
    if x:
        out += [[(-a, b) for a, b in p] for p in out]
    if y:
        out += [[(a, -b) for a, b in p] for p in out]
    return out


def _diamond(w: float, h: float) -> list:
    return [(-w, 0), (0, h), (w, 0), (0, -h), (-w, 0)]


def _ram_horn() -> list:  # koçboynuzu
    horn = [(0, .18), (0, .55), (.22, .55), (.22, .95), (.88, .95), (.88, .28),
            (.46, .28), (.46, .60), (.66, .60)]
    return _mirrored(horn) + [_diamond(.16, .2)]


def _eye() -> list:  # göz
    rings = [_diamond(.9, 1.0), _diamond(.58, .64), _diamond(.22, .25)]
    return (rings + _mirrored([(.22, 0), (.58, 0)], y=False)
            + _mirrored([(0, .25), (0, .64)], x=False))


def _tree() -> list:  # hayat ağacı
    out = [[(0, -1), (0, .72)], [(-.16, .86), (0, 1.0), (.16, .86), (0, .72), (-.16, .86)]]
    for y, w in ((-.55, .88), (-.12, .62), (.31, .38)):
        out += _mirrored([(0, y), (w, y), (w, y + .34), (w - .17, y + .34),
                          (w - .17, y + .17)], y=False)
    return out + _mirrored([(0, -.78), (.45, -1.0), (.85, -1.0)], y=False)


def _wolf_mouth() -> list:  # kurt ağzı
    jaw = [(0, .14), (.3, .42), (.3, .92), (.9, .92), (.9, .46), (.58, .46), (.58, .68)]
    return _mirrored(jaw) + _mirrored([(.9, 0), (.55, 0), (.4, .18)], y=False)


MOTIFS = {"ram_horn": _ram_horn, "eye": _eye, "tree": _tree, "wolf_mouth": _wolf_mouth}
MOST_MOTIFS = 5  # more would not fit between the bead and the edge


def _segments(names: tuple) -> np.ndarray:
    """Short pieces of one side: x0, v0, x1, v1, draw order, cell, is a link."""
    out = []
    for cell, motif in enumerate(MOTIFS[name]() for name in names):
        left = _GAP + _CELL * cell
        middle, right = left + _CELL / 2, left + _CELL
        paths = [[(middle + u * _CELL * 0.42, v) for u, v in path] for path in motif]
        links = [[(middle + _CELL * 0.42, 0), (right - 5, 0), (right, .14), (right + 5, 0),
                  (right, -.14), (right - 5, 0)],
                 [(left, 0), (middle - _CELL * 0.42, 0)]]
        for number, path in enumerate(paths + links):
            points = np.array(path, float)
            steps = np.diff(points, axis=0) * (1.0, _HALF)
            lengths = np.hypot(steps[:, 0], steps[:, 1])
            total, done = lengths.sum(), 0.0
            for a, b, length in zip(points, points[1:], lengths):
                pieces = int(length / 6) + 1
                for i in range(pieces):
                    p = a + (b - a) * (i / pieces)
                    q = a + (b - a) * ((i + 1) / pieces)
                    order = cell + _LAG * (done + length * (i + 1) / pieces) / total
                    out.append((*p, *q, order, cell, number >= len(paths)))
                done += length
    return np.array(out, float)


class Motif:
    """Lays the band over finished frames."""

    def __init__(self, features: AudioFeatures, clock: ColourClock, names: tuple,
                 bead: tuple, canvas: tuple, size: tuple, titles: np.ndarray | None = None,
                 height: float = 1.0):
        """`titles`: canvas-sized RGBA lettering the band must leave untouched.

        `height` flattens the band, for a cover whose title sits low.
        """
        self._features, self._clock = features, clock
        self._half = _HALF * height
        self._cells = len(names)
        width, height = size
        self._unit = width / 1920
        self._cx = bead[0] * width / canvas[0]
        self._cy = bead[1] * height / canvas[1]
        self._top = max(int(self._cy - _ABOVE * self._unit), 0)
        self._shape = (height - self._top, width, 3)
        self._segments = _segments(names)
        self._phase = np.cumsum(0.10 + 0.55 * clock.lively) / features.fps
        kicks = loud_kicks(features)
        self._kicks = np.array([time for time, _ in kicks])
        self._strengths = np.array([strength for _, strength in kicks])
        self._flashes = np.array([clock.flash(time) for time, _ in kicks]).reshape(-1, 3)
        rows = np.arange(self._top, height)
        ground = 1 - _DIM * smooth((rows - self._top) / (70 * self._unit))
        self._ground = np.empty(self._shape, np.uint8)
        self._ground[:] = np.round(255 * ground)[:, None, None]
        self._lettering = None
        if titles is not None:
            alpha = cv2.resize(titles[..., 3], size, interpolation=cv2.INTER_LINEAR)
            self._lettering = cv2.merge([alpha[self._top:]] * 3)

    def apply(self, frame: np.ndarray, index: int) -> np.ndarray:
        """A copy of `frame` with the band of video frame `index` on it."""
        out = frame.copy()
        below = cv2.multiply(out[self._top:], self._ground, scale=1 / 255)
        light = self._light(index)
        if light is not None:  # screen the light over the darkened ground
            below = cv2.bitwise_not(cv2.multiply(
                cv2.bitwise_not(below), cv2.bitwise_not(light), scale=1 / 255))
        if self._lettering is not None:
            below = cv2.add(
                cv2.multiply(below, cv2.bitwise_not(self._lettering), scale=1 / 255),
                cv2.multiply(out[self._top:], self._lettering, scale=1 / 255))
        out[self._top:] = below
        return out

    def _pulse(self, time: float, distance: np.ndarray) -> tuple:
        """Strength and colour of the recent kicks' light, travelling out from the bead."""
        pulse = np.zeros(len(distance))
        colour = np.zeros((len(distance), 3))
        first, last = np.searchsorted(self._kicks, (time - _PULSE_LIFE, time), side="right")
        for number in range(first, last):
            age = time - self._kicks[number]
            front = _GAP + age * _PULSE_SPEED
            light = (self._strengths[number] * (1 - age / _PULSE_LIFE)
                     * np.exp(-((distance - front) / _PULSE_WIDTH) ** 2))
            pulse += light
            colour += light[:, None] * self._flashes[number]
        # Where two pulses meet, each colours the place by its share of the light.
        colour /= np.maximum(pulse, 1e-9)[:, None]
        return np.clip(pulse, 0, 1), colour

    def _light(self, index: int) -> np.ndarray | None:
        """The band's own light, (rows, width, 3) uint8; None while nothing is drawn."""
        time = index / self._features.fps
        share, level, pen = drawing(self._clock.sections, time)
        if share <= 0 or level <= 0:
            return None
        now, colours = self._features.at(index), self._clock.at(index)
        lively, unit = colours.lively, self._unit
        s = self._segments
        progress = share * (self._cells + _LAG)
        phase = self._phase[index]
        bands = np.array([part.mean() for part in np.array_split(now.spectrum, self._cells)])
        lift = 0.74 + 0.32 * np.clip(bands * (0.35 + 0.65 * lively), 0, 1)
        cell = s[:, 5].astype(int)
        distance = (s[:, 0] + s[:, 2]) / 2
        pulse, neon = self._pulse(time, distance)

        span = _CELL * self._cells

        def along(x: np.ndarray) -> np.ndarray:
            """The song's gradient at `x`, from the bead to the tip of the band."""
            return self._clock.along(index, np.clip((x - _GAP) / span, 0, 1))

        colour = along(distance) * np.where(s[:, 6:7] > 0, _LINK_LIGHT, 1.0)
        wave = 0.5 + 0.5 * np.sin(distance / 55 - phase * 14)
        shine = (0.58 + 0.2 * wave + 0.22 * bands[cell] * lively)[:, None]
        colour = colour * shine
        neon = neon + (255 - neon) * (_HOT * pulse ** 3)[:, None]
        colour = colour + (neon - colour) * (_NEON * pulse)[:, None]
        tip = np.zeros(len(s))
        if pen:
            tip = np.clip(1 - (progress - s[:, 4]) / 0.16, 0, 1)
        colour = colour + (255 - colour) * tip[:, None]

        layer = np.zeros(self._shape, np.uint8)

        def point(x: float, y: float) -> tuple:
            """Sixteenths of a pixel, from offsets to the bead in 1920 wide units."""
            return (int(round((self._cx + x * unit) * 16)),
                    int(round((self._cy + y * unit - self._top) * 16)))

        def thick(pixels: float) -> int:
            return max(int(round(pixels * unit)), 1)

        # A fine spectrum behind the motif, growing out with it.
        reach = _GAP + _CELL * min(progress, self._cells)
        spacing = span / len(now.spectrum)
        places = _GAP + spacing * (np.arange(len(now.spectrum)) + 0.5)
        shades = along(places) * (0.26 + 0.34 * lively)
        for x, value, shade in zip(places, now.spectrum, shades.tolist()):
            if x > reach:
                break
            height = 3 + self._half * 0.95 * float(value)
            for side in (-1, 1):
                cv2.line(layer, point(side * x, -height), point(side * x, height), shade,
                         thick(1), cv2.LINE_AA, 4)

        shown = s[:, 4] <= progress
        grow = lift[cell] * (1 + 0.1 * pulse) * self._half
        shades = np.clip(colour // _SHADE * _SHADE + _SHADE // 2, 0, 255)
        shades = np.column_stack([shades, np.where((pulse > 0.45) | (tip > 0.3), 3, 2)])[shown]
        x = s[shown][:, (0, 2)]
        y = -s[shown][:, (1, 3)] * grow[shown, None]
        # Both sides at once: (pieces, two ends, x and y) in sixteenths of a pixel.
        ends = np.concatenate([np.stack([side * x, y], axis=2) for side in (-1, 1)])
        ends = ends * unit + (self._cx, self._cy - self._top)
        ends = np.round(ends * 16).astype(np.int32)
        kinds, kind = np.unique(np.tile(shades, (2, 1)), axis=0, return_inverse=True)
        for number, (red, green, blue, width) in enumerate(kinds.tolist()):
            cv2.polylines(layer, list(ends[kind.ravel() == number]), False, (red, green, blue),
                          thick(width), cv2.LINE_AA, 4)
        for i in np.nonzero(shown & (tip > 0.88))[0]:
            for side in (-1, 1):
                cv2.circle(layer, point(side * s[i, 2], -s[i, 3] * self._half * lift[cell[i]]),
                           thick(2) * 16, (255, 255, 255), -1, cv2.LINE_AA, 4)

        # The bead's own ring answers each kick.
        kick = now.kick * float(gate(now.energy))
        presence = min(share * 8, 1.0)
        latest = np.searchsorted(self._kicks, time, side="right") - 1
        outer = self._flashes[latest] if latest >= 0 else colours.main
        # Both rings stay outside the painted bead (about 46 from its middle).
        for radius, strength, tone in ((53 + 5 * kick, 0.55 + 0.45 * kick, colours.main),
                                       (60 + 10 * kick, 0.7 * kick, outer)):
            if strength > 0.03:
                cv2.circle(layer, point(0, 0), int(round(radius * unit * 16)),
                           (tone * strength * presence).tolist(), thick(2), cv2.LINE_AA, 4)

        # Glows are soft, so they are blurred small: half size near, quarter size far.
        glow = cv2.convertScaleAbs(layer, alpha=level)
        rows, columns = self._shape[:2]
        half = cv2.resize(glow, (columns // 2, rows // 2), interpolation=cv2.INTER_AREA)
        quarter = cv2.resize(half, (columns // 4, rows // 4), interpolation=cv2.INTER_AREA)
        near = cv2.resize(cv2.GaussianBlur(half, (0, 0), 1.75 * unit), (columns, rows))
        far = cv2.resize(cv2.GaussianBlur(quarter, (0, 0), 3.5 * unit), (columns, rows))
        glow = cv2.addWeighted(glow, 1.0, near, 0.7 + 0.3 * lively, 0.0)  # saturates at 255
        return cv2.addWeighted(glow, 1.0, far, 0.8 + 0.8 * kick, 0.0)
