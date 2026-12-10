"""A layer that changes its colour with the song.

The painting is recoloured once for each look. In a section the next look takes
over around every eight-bar mark, and the layer pales while it does; in a break
it rests a little pale.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from visualizer.colours import Section, smooth

_FEATHER = 7  # pixels over which a kept place blends into the new colour
_NEAR, _SPAN = 0.45, 0.6  # where fading starts and how far it takes, in reaches
_STEADY = 12  # kicks in a row a beat apart: the build-up is over
_HIT_LAG, _HIT_HALF = 0.025, 0.04  # `on_beat`: a change starts just before its kick and is over at once


def recolour(rgb: np.ndarray, look: dict, area: dict) -> np.ndarray:
    """The painting (H, W, 3, light on black) as one look shows it.

    A higher `gamma` thins out the faint strokes. `stops` paints the light in
    new colours; without them it keeps its own. `fade` dims what is far from
    `area["trunks"]`, and the ellipses in `area["keep"]` stay as painted.
    """
    art = rgb.astype(np.float32) / 255
    light = art.max(axis=2)
    level = light ** look["gamma"]
    if "stops" in look:
        places = [0.0] + [place for place, _ in look["stops"]]
        colours = np.array([(0, 0, 0)] + [colour for _, colour in look["stops"]], float) / 255
        new = np.stack([np.interp(level, places, channel) for channel in colours.T], axis=2)
    else:
        new = art * (level / np.maximum(light, 1e-6))[..., None]
    if "tint" in look:  # multiplies the colours, so the painted relief and shading stay
        new = new * np.array(look["tint"], np.float32)
    height, width = light.shape
    far = np.zeros_like(light)
    if area.get("trunks"):
        y, x = np.mgrid[0:height, 0:width]
        reach_x, reach_y = area["reach"]
        away = np.min([np.hypot((x - at_x) / reach_x, (y - at_y) / reach_y)
                       for at_x, at_y in area["trunks"]], axis=0)
        far = np.clip((away - _NEAR) / _SPAN, 0, 1)
    new *= (look["strength"] * (1 - look["fade"] * far))[..., None]
    if area.get("keep"):
        mask = Image.new("L", (width, height))
        draw = ImageDraw.Draw(mask)
        for x, y, radius_x, radius_y in area["keep"]:
            draw.ellipse((x - radius_x, y - radius_y, x + radius_x, y + radius_y), fill=255)
        kept = np.asarray(mask.filter(ImageFilter.GaussianBlur(_FEATHER)), np.float32) / 255
        new += (art - new) * kept[..., None]
    return np.round(np.clip(new, 0, 1) * 255).astype(np.uint8)


def liveliness(sections: list[Section], time: float) -> float:
    """0 in a break, 1 in a section; rises over the bar before, falls over two after."""
    return max((float(smooth((time - s.start) / s.bar + 1)
                      * (1 - smooth((time - s.end) / (2 * s.bar))))
                for s in sections), default=0.0)


class LookClock:
    """Which two looks a frame mixes, and how strongly the layer shows.

    With `on_beat` the looks change on every kick once a section's kick runs
    steadily. Before that, through the `build_bars` ahead of the section and its
    broken opening kicks, they keep the pace of `every_bars`.
    """

    def __init__(self, sections: list[Section], config: dict, kicks=()):
        self._sections = sections
        self._count = len(config["variants"])
        self._dip, self._rest = config["dip"], config["rest"]
        self._changes = []  # (middle, half of its length), seconds
        previous = None
        for section in sections:
            half = config["glide_bars"] * section.bar / 2
            if config.get("on_beat"):
                step = config["every_bars"] * section.bar
                mark = section.start - config.get("build_bars", 0) * section.bar
                mark = max(mark, previous.end + step if previous else 0.0)
                drop = steady_from(section, kicks)
                while mark + half < drop - _HIT_HALF:
                    self._changes.append((mark, half))
                    mark += step
                self._changes += [(beat + _HIT_LAG, _HIT_HALF)
                                  for beat in steady_beats(section, kicks)]
                previous = section
                continue
            if previous and not config.get("still_in_breaks"):  # the break brings the next colour
                gap = section.start - previous.end
                self._changes.append((previous.end + gap / 2, min(half, gap / 2)))
            step = config["every_bars"] * section.bar
            ease = config.get("ease_out_bars", 0) * section.bar  # last bars before the end: slower and slower
            mark = section.start + step
            while mark < section.end - half:
                slow = 1 + 5 * float(smooth((mark - (section.end - ease)) / ease)) if ease else 1.0
                self._changes.append((mark, half * slow))
                mark += step * slow
            previous = section

    def at(self, time: float) -> tuple[int, int, float, float]:
        """(look going out, look coming in, share of the second, opacity)."""
        opacity = self._rest + (1 - self._rest) * liveliness(self._sections, time)
        done = 0
        for middle, half in self._changes:
            if time >= middle + half:
                done += 1
            elif time > middle - half:
                through = (time - middle + half) / (2 * half)
                pale = 1 - (1 - self._dip) * float(np.sin(np.pi * through)) ** 2
                return (done % self._count, (done + 1) % self._count,
                        float(smooth(through)), min(opacity, pale))
        return done % self._count, done % self._count, 0.0, opacity


def steady_from(section: Section, kicks) -> float:
    """Where the section's kick turns steady: the first of a run a beat apart."""
    heard = [float(k) for k in kicks if section.start - 0.01 <= k <= section.end + 0.01]
    regular = [abs(b - a - section.beat) < 0.15 * section.beat for a, b in zip(heard, heard[1:])]
    for number in range(len(regular) - _STEADY + 1):
        if all(regular[number:number + _STEADY]):
            return heard[number]
    return section.start


def steady_beats(section: Section, kicks) -> list[float]:
    """The section's beats from where its kick turns steady."""
    drop = steady_from(section, kicks)
    return [beat for beat in _beats(section, kicks) if beat >= drop]


def _beats(section: Section, kicks) -> list[float]:
    """The section's kicks, with a beat put wherever one was not heard."""
    heard = [float(k) for k in kicks if section.start - 0.01 <= k <= section.end + 0.01]
    out = heard[:1]
    for kick in heard[1:]:
        last = out[-1]
        count = max(int(round((kick - last) / section.beat)), 1)
        out += [last + (kick - last) * n / count for n in range(1, count + 1)]
    return out


class MorphClock:
    """When a layer is its second painting: around each eight-bar mark, for a few bars."""

    def __init__(self, sections: list[Section], config: dict):
        self._windows = []  # (turns, comes back, length of a turn), seconds
        for section in sections:
            step = config["every_bars"] * section.bar
            hold = config["hold_bars"] * section.bar
            mark = section.start + step
            while mark < section.end - hold / 2:
                self._windows.append((mark, min(mark + hold, section.end),
                                      config["glide_bars"] * section.bar))
                mark += step

    def at(self, time: float) -> tuple[int, int, float, float]:
        """The same shape as LookClock.at: here only the share of the second painting moves."""
        share = max((float(smooth((time - turns) / glide + 0.5)
                           * (1 - smooth((time - back) / glide + 0.5)))
                     for turns, back, glide in self._windows), default=0.0)
        return 0, 1, share, 1.0


class TurnClock:
    """The gain of a layer while two parts of the painting take turns to shine.

    In a section the two `gains` swap every few bars, over the bar before the
    mark. Away from the sections the layer is as painted.
    """

    def __init__(self, sections: list[Section], config: dict):
        self._sections, self._gains = sections, config["gains"]
        self._every, self._fade = config["every_bars"], config["fade_bars"]

    def at(self, time: float) -> float:
        total = weight = 0.0
        for section in self._sections:
            # Comes in over the bar before a section, leaves over the bar after.
            near = float(smooth((time - section.start) / section.bar + 1)
                         * smooth((section.end - time) / section.bar + 1))
            if near > 0:
                total += near * self._turn(section, time)
                weight += near
        if not weight:
            return 1.0
        return 1.0 + min(weight, 1.0) * (total / weight - 1.0)

    def _turn(self, section: Section, time: float) -> float:
        step = self._every * section.bar
        turn = int(max(time - section.start, 0.0) // step)
        now = self._gains[turn % 2]
        mark = section.start + (turn + 1) * step
        if mark >= section.end:
            return now
        share = float(smooth((time - mark) / (self._fade * section.bar) + 1))
        return now + (self._gains[(turn + 1) % 2] - now) * share


class EyeClock:
    """How the eyes shine: 0 out, 1 as painted, above 1 flaring."""

    def __init__(self, sections: list[Section], config: dict,
                 morph: MorphClock | None = None):
        self._sections, self._morph = sections, morph
        self._rest, self._flare = config["rest"], config["flare"]
        # A glow above the painted eyes: 0.6 of it in a break, all of it in a section,
        # breathing down by `depth` of itself every `period` seconds.
        self._glow, self._breath = config.get("glow", 0.0), config.get("breath")

    def at(self, time: float) -> float:
        live = liveliness(self._sections, time)
        level = self._rest + (1 - self._rest) * live
        if self._glow:
            glow = self._glow * (0.6 + 0.4 * live)
            if self._breath:
                turn = 2 * np.pi * time / self._breath["period"]
                glow *= 1 - self._breath["depth"] * 0.5 * (1 - np.cos(turn))
            level += glow
        if self._morph:
            level += (self._flare - 1) * self._morph.at(time)[2]
        return level

