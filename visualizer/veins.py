"""Draw a painting of glowing veins stroke by stroke, outward from one point.

Nothing is painted anew. The painting is only uncovered, in the order a pen would
travel along its bright lines, with a light at the tip of the stroke.
"""
import cv2
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from visualizer.colours import Section, smooth
from visualizer.power import full_entries

_DONE = 2.0  # any progress past the last stroke
_SPAN = 1.1  # progress at which the tip's light has left the farthest vein


def _tips(tip) -> list:
    """`tip` as a list of points: one [x, y], or several of them (a drawing that starts
    in more than one place at once, such as a mirrored pair)."""
    return [tuple(tip)] if np.ndim(tip) == 1 else [tuple(point) for point in tip]


def _along(walk: np.ndarray, starts: list) -> np.ndarray:
    """For every vein pixel, in `nonzero` order, the distance along the veins from
    the one nearest any of `starts`; infinite where no vein leads."""
    height, width = walk.shape
    index = np.full(walk.shape, -1, np.int64)
    count = int(walk.sum())
    index[walk] = np.arange(count)
    rows, columns, costs = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):  # each pair of neighbours once
        a = index[max(-dy, 0):height - max(dy, 0), max(-dx, 0):width - max(dx, 0)]
        b = index[max(dy, 0):height - max(-dy, 0), max(dx, 0):width - max(-dx, 0)]
        both = (a >= 0) & (b >= 0)
        rows.append(a[both])
        columns.append(b[both])
        costs.append(np.full(int(both.sum()), np.hypot(dy, dx)))
    graph = coo_matrix((np.concatenate(costs), (np.concatenate(rows), np.concatenate(columns))),
                       shape=(count, count)).tocsr()
    ys, xs = np.nonzero(walk)
    firsts = [int(np.argmin(np.hypot(xs - start[0], ys - start[1]))) for start in starts]
    return dijkstra(graph, directed=False, indices=firsts, min_only=True)


def drawing_order(rgba: np.ndarray, tip: tuple, straight_only: bool = False) -> np.ndarray:
    """(H, W, 3) uint8: when each pixel is drawn (0..255), how much of a vein it
    is, and the halo around the veins. With `straight_only` it is drawn by plain
    distance from the tip, so a broad solid shape fills without holes."""
    grey = rgba[..., :3].astype(np.float32) @ np.array([0.25, 0.45, 0.3], np.float32)
    # A vein is what stands out brightly against its close surroundings.
    ridge = np.clip((grey - cv2.GaussianBlur(grey, (0, 0), 3) - 4) / 35, 0, 1)
    walk = cv2.dilate((ridge > 0.2).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    height, width = grey.shape
    y, x = np.mgrid[0:height, 0:width]
    tips = _tips(tip)
    straight = np.min([np.hypot(x - point[0], y - point[1]) for point in tips], axis=0)
    if straight_only:
        lit = grey > 20
        reach = np.percentile(straight[lit], 99.5) if lit.any() else straight.max()
        when = np.clip(straight / max(reach, 1e-6), 0, 1).astype(np.float32)
    elif walk.any():
        near = straight[walk]
        along = _along(walk, tips)
        along = np.where(np.isfinite(along), along, near * 1.4)
        # Mostly along the veins, partly by plain distance, so loose strands keep up.
        when_walk = (0.55 * along / max(np.percentile(along, 99), 1e-6)
                     + 0.45 * near / max(np.percentile(near, 99), 1e-6))
        when = np.zeros((height, width), np.float32)
        when[walk] = np.clip(when_walk / max(np.percentile(when_walk, 99.5), 1e-6), 0, 1)
        # The haze between the veins appears with the nearest vein.
        nearest = ndimage.distance_transform_edt(~walk, return_distances=False,
                                                 return_indices=True)
        when = when[nearest[0], nearest[1]]
    else:
        when = straight / max(straight.max(), 1e-6)
    halo = np.clip(cv2.GaussianBlur(ridge, (0, 0), 3) * 3.0, 0, 1)
    return np.round(np.dstack([when, ridge, halo]) * 255).astype(np.uint8)


class DrawClock:
    """When the painting is drawn anew: with each section and every few bars of it.

    Over the bar before, it pales to `faint`; then the drawing runs. The repeats
    within a section pale only to `faint_repeat`, when that is given. With
    `tip_colours`, the light at the tip takes them in turn, drawing by drawing.
    `opening` draws it once as the video starts (after `after` seconds, over `seconds` or `bars`), and `entry` gives the drawing of
    a full entry (power.full_entries) its own length and paling. `offset_bars` starts
    each section's drawings that many bars late, so two layers can take turns.

    Across a long gap between sections (a break of at least `min_bars`):
    `leave` undraws the painting back to its tip over `bars` as the section ends and
    keeps it at its own `faint` until the next drawing; `gaps` draws it every
    `every_bars` through the break instead, and with `only` the painting shows in
    such breaks alone, paling away over the last bar of each.
    """

    def __init__(self, sections: list[Section], config: dict):
        self._colours = config.get("tip_colours")
        self._opening = config.get("opening")
        if self._opening:  # waits `after` seconds, then draws over `seconds` (or `bars`)
            bar = sections[0].bar if sections else 2.0
            self._opening_wait = self._opening.get("after", 0.0)
            self._opening_length = self._opening.get("seconds") or self._opening["bars"] * bar
        entry = config.get("entry")
        self._drawings = []  # (start s, length s, paling s, faint)
        only_opening = config.get("only_opening", False)  # drawn once as the video starts
        for section, full in zip([] if only_opening else sections, full_entries(sections)):
            usual = config["draw_bars"] * section.bar
            length, faint = usual, config["faint"]
            if full and entry:
                length, faint = entry["bars"] * section.bar, entry["faint"]
            mark = section.start + config.get("offset_bars", 0) * section.bar
            pale = config.get("pale_bars", 1) * section.bar  # how slowly it pales before
            while mark + length <= section.end + section.bar:
                if not (config.get("skip_first") and mark == sections[0].start):
                    self._drawings.append((mark, length, pale, faint))
                length, faint = usual, config.get("faint_repeat", config["faint"])
                mark += config["every_bars"] * section.bar
        self._leaves, self._breaks = [], []  # (start, length, faint, until); (start, end)
        leave, gaps = config.get("leave"), config.get("gaps")
        self._only_breaks = bool(gaps and gaps.get("only"))
        if self._only_breaks:
            self._drawings = []
        for section, after in zip(sections, sections[1:]):
            bar, gap = section.bar, after.start - section.end
            if leave and gap >= leave.get("min_bars", 8) * bar:
                self._leaves.append((section.end, leave["bars"] * bar, leave["faint"], after.start))
            if gaps and gap >= gaps.get("min_bars", 8) * bar:
                self._breaks.append((section.end, after.start))
                mark, length = section.end, gaps["draw_bars"] * bar
                while mark + length <= after.start:
                    self._drawings.append((mark, length, bar, gaps["faint"]))
                    mark += gaps["every_bars"] * bar
                self._drawings.append((after.start, 0.0, bar, 0.0))  # pales away at the end
        self._drawings.sort()

    def at(self, time: float) -> tuple:
        """(progress, brightness of what is not drawn yet).

        Progress runs from 0 to 1.1; below 0 nothing is lit at the tip yet, and
        past 1.1 the painting is whole. While a drawing with `tip_colours` runs,
        its colour (r, g, b of 0..255) comes third.
        """
        if self._opening and time < self._opening_wait:
            return -0.1, self._opening["faint"]
        if self._opening and time < self._opening_wait + self._opening_length:
            return self._drawing(0, (time - self._opening_wait) / self._opening_length,
                                 self._opening["faint"])
        for start, length, faint, until in self._leaves:
            if start <= time < start + length:  # undrawn back to the tip
                return self._drawing(0, 1.0 - (time - start) / length, faint)
            if start + length <= time < until:
                return -0.1, faint
        if self._only_breaks and not any(start <= time < end for start, end in self._breaks):
            return -0.1, 0.0
        for number, (start, length, pale, faint) in enumerate(self._drawings):
            if start - pale < time < start:
                part = float(smooth((time - start) / pale + 1))
                return -0.1, 1.0 - (1.0 - faint) * part
            if start <= time < start + length:
                return self._drawing(number, (time - start) / length, faint)
        return _DONE, 1.0

    def _drawing(self, number: int, through: float, faint: float) -> tuple:
        drawn = _SPAN * through, faint
        if self._colours:
            return (*drawn, self._colours[number % len(self._colours)])
        return drawn
