"""How strongly the light effects show, planned over the whole track.

0 is faint, 1 full force. A video opens at full force; so do its first kicks and
every return after a long break. Between them the level follows the loudness, and
it sinks slowly through a long break. See notlar/guc-egrisi.md.
"""
import numpy as np
from scipy.ndimage import uniform_filter1d

from visualizer.audio import AudioFeatures
from visualizer.colours import Section, smooth

_RISE, _OPENING, _DRAWN_BACK = 6.0, 7.0, 6.0  # slowly up from nothing, full until, then down
_HEARD = 0.005  # share of the loudest sound that counts as the track having begun
_STORY = 0.15, 0.6  # the levels at which nothing and everything is awake
_WAKING = 0.1
_UNVEIL_BARS = 8  # bars from the first sound in which an unveiled layer opens half way  # how much of the story a layer takes to come fully awake
_DRAWING = 0.4  # how much of the story a waking layer takes to be drawn whole
_BORN_UNTIL = 6.0  # the last second at which the opening starts a pulse
_PULSE_LIFE = 6.0  # seconds after which a pulse has long left the picture
_BEAT = 0.44  # when the track has no section to take it from
_LONG_BARS = 4  # a break at least this long ends in full force again
_FALL_BARS = 8
_HELD = 4, 1  # bars at the top of a full entry, and of an ordinary one
_TOP = 1.0, 0.85
_ASIDE = (0.2, 0.75, 1.0)  # the levels at which `response` gives low, 1 and high


def full_entries(sections: list[Section]) -> list[bool]:
    """Which sections come in at full force: the first, and those after a long break."""
    return [number == 0 or section.start - sections[number - 1].end >= _LONG_BARS * section.bar
            for number, section in enumerate(sections)]


def peak(level: float) -> float:
    """The share of the effects saved for full force: eyes, the lit throne."""
    return float(smooth((level - 0.9) / 0.1))


def presence(level: float) -> float:
    """How much of a layer's light shows at all: none at no power."""
    return float(smooth(level / _ASIDE[0]))


def drive(level: float) -> float:
    """How loud the effects take the music to be, whatever it does."""
    return float(smooth((level - 0.5) / 0.4))


def halo(level: float) -> float:
    """How much of a layer's halo shows: none in the quieter half."""
    return float(smooth((level - 0.7) / 0.3))


def response(level: float, between: tuple) -> float:
    """A factor: `between[0]` when faint, 1 in an ordinary section, `between[1]` at full."""
    low, high = between
    return float(np.interp(level, _ASIDE, (low, 1.0, high)))


class PowerClock:
    def __init__(self, features: AudioFeatures, sections: list[Section]):
        self._fps = features.fps
        frames = features.frames
        times = np.arange(frames) / self._fps
        bar = sections[0].bar if sections else 4 * _BEAT
        self._beat = sections[0].beat if sections else _BEAT
        loud = _loudness(features, 2 * bar)

        first = sections[0].start if sections else times[-1] + 1.0
        level = 0.15 + 0.4 * np.clip(times / first, 0, 1) + 0.1 * loud  # the intro climbs
        for section in sections:
            inside = (times >= section.start) & (times <= section.end)
            level[inside] = 0.6 + 0.3 * loud[inside]

        full = full_entries(sections)
        for number, section in enumerate(sections):  # the breaks, and the end
            last = number == len(sections) - 1
            until = features.frames / self._fps if last else sections[number + 1].start
            gap = (times > section.end) & (times < until)
            if not gap.any():
                continue
            long = last or full[number + 1]
            floor = 0.2 + 0.15 * loud[gap] if long else np.full(int(gap.sum()), 0.5)
            leaving = level[min(int(section.end * self._fps), frames - 1)]
            floor = np.minimum(floor, leaving)
            span = min(_FALL_BARS * section.bar,
                       max(until - section.end - section.bar, section.bar))
            level[gap] = leaving + (floor - leaving) * smooth((times[gap] - section.end) / span)

        for section, whole in zip(sections, full):  # up over the bar before, then held
            top, held = (_TOP[0], _HELD[0]) if whole else (_TOP[1], _HELD[1])
            share = (smooth((times - section.start) / section.bar + 1)
                     * (1 - smooth((times - section.start - held * section.bar)
                                   / (2 * section.bar))))
            level = level + (np.maximum(top, level) - level) * share

        begun = self.begun = _first_sound(features)
        self.bar = self._bar = bar
        self._first = first
        rise = smooth((times - begun) / _RISE)
        opening = 1 - smooth((times - begun - _OPENING) / _DRAWN_BACK)
        self._level = rise * (level + (1 - level) * opening)

    def at(self, time: float) -> float:
        index = min(max(round(time * self._fps), 0), len(self._level) - 1)
        return float(self._level[index])

    def for_layer(self, time: float, wake: float | None = None, keep: float = 0.0) -> float:
        """The level for a layer that wakes at `wake` (0 first, 1 last) of the story.

        The story follows the level, so layers wake in order as the intro climbs and
        sleep in reverse through a break. A layer never falls below `keep`.
        """
        level = self.at(time)
        if wake is not None:
            level *= float(smooth((self._story(level) - wake) / _WAKING))
        return max(level, keep)

    def drawn(self, time: float, wake: float) -> float:
        """How much of a layer waking at `wake` is drawn: 0 nothing, 1 whole.

        It is drawn as it wakes, slowly enough to watch, and undrawn as it sleeps.
        """
        return float(np.clip((self._story(self.at(time)) - wake) / _DRAWING, 0.0, 1.0))

    def in_intro(self, time: float) -> bool:
        return time < self._first

    def unveiled(self, time: float, bars: float | None = None) -> float:
        """How much of a layer opened by the bar through the intro is drawn: 0 to 1.

        Half in the first eight bars from the first sound, the rest slowly until the
        first entry (half way to the entry when the intro is shorter than that).
        Given `bars`, it opens evenly in that many bars instead.
        """
        span = self._first - self.begun
        if span <= 0 or time >= self._first:
            return 1.0
        if bars:
            return float(np.clip((time - self.begun) / (bars * self._bar), 0.0, 1.0))
        half = min(_UNVEIL_BARS * self._bar, span / 2)
        since = time - self.begun
        if since <= half:
            return float(max(since, 0.0) / half / 2)
        return float(0.5 + 0.5 * (since - half) / (span - half))

    @staticmethod
    def _story(level: float) -> float:
        return (level - _STORY[0]) / (_STORY[1] - _STORY[0])

    def pulses(self, time: float) -> tuple:
        """Ages of the pulses the opening sends out on the beat, newest first."""
        born = np.arange(0.0, _BORN_UNTIL + 1e-6, self._beat)
        ages = time - born[born <= time + 0.5 / self._fps]
        return tuple(float(max(age, 0.0)) for age in ages[::-1] if age < _PULSE_LIFE)


def _first_sound(features: AudioFeatures) -> float:
    """The second at which the track is first heard."""
    heard = features.energy if features.loudness is None else features.loudness
    heard = np.asarray(heard, float)
    loud = np.flatnonzero(heard > _HEARD * max(np.percentile(heard, 98), 1e-9))
    return float(loud[0]) / features.fps if len(loud) else 0.0


def _loudness(features: AudioFeatures, window: float) -> np.ndarray:
    """0 for the track's quiet stretches, 1 for its loudest, smoothed over `window`."""
    heard = features.energy if features.loudness is None else features.loudness
    size = max(int(window * features.fps), 1)
    decibels = 20 * np.log10(np.maximum(uniform_filter1d(heard.astype(float), size), 1e-5))
    low, high = np.percentile(decibels, (8, 95))
    if high - low < 1.0:  # all of a piece
        return np.full(len(heard), 0.5)
    return np.clip((decibels - low) / (high - low), 0.0, 1.0)
