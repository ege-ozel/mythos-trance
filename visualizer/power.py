"""How strongly the light effects show, planned over the whole track.

0 is faint, 1 full force. A video opens at full force; so do its first kicks and
every return after a long break. Between them the level follows the loudness, and
it sinks slowly through a long break. See notlar/guc-egrisi.md.
"""
import numpy as np
from scipy.ndimage import uniform_filter1d

from visualizer.audio import AudioFeatures
from visualizer.colours import Section, smooth

_OPENING, _DRAWN_BACK = 3.0, 6.0  # seconds at full force, then seconds to come down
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

        level = 0.2 + 0.25 * loud  # the intro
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

        opening = 1 - smooth((times - _OPENING) / _DRAWN_BACK)
        self._level = level + (1 - level) * opening

    def at(self, time: float) -> float:
        index = min(max(round(time * self._fps), 0), len(self._level) - 1)
        return float(self._level[index])

    def pulses(self, time: float) -> tuple:
        """Ages of the pulses the opening sends out on the beat, newest first."""
        born = np.arange(0.0, _BORN_UNTIL + 1e-6, self._beat)
        ages = time - born[born <= time + 0.5 / self._fps]
        return tuple(float(max(age, 0.0)) for age in ages[::-1] if age < _PULSE_LIFE)


def _loudness(features: AudioFeatures, window: float) -> np.ndarray:
    """0 for the track's quiet stretches, 1 for its loudest, smoothed over `window`."""
    heard = features.energy if features.loudness is None else features.loudness
    size = max(int(window * features.fps), 1)
    decibels = 20 * np.log10(np.maximum(uniform_filter1d(heard.astype(float), size), 1e-5))
    low, high = np.percentile(decibels, (8, 95))
    if high - low < 1.0:  # all of a piece
        return np.full(len(heard), 0.5)
    return np.clip((decibels - low) / (high - low), 0.0, 1.0)
