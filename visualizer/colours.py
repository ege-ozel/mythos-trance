"""Colours that follow the song: calm in breaks, ice blue and violet in sections.

In a section a gradient between the two runs along the motif and slides: every
eight bars its two ends have changed places, and it never stops on the way.
Each kick's light has a neon colour of its own, from a loop of a few bars.
"""
from dataclasses import dataclass

import numpy as np

from visualizer.audio import AudioFeatures, gate

STATES = ("calm", "ice", "violet")
_CALM, _ICE, _VIOLET = range(3)
_GAP_BEATS = 3  # a longer silence of kicks ends a section
_MIN_KICKS = 16  # four bars
_PHRASE_BEATS = 32  # eight bars
_ENTRY_LEAD = 0.12  # the colour starts to change just ahead of the first kick
_RAMP = np.linspace(0.0, 1.0, 9)  # places at which a frame carries the gradient


@dataclass(frozen=True)
class Section:
    start: float  # first kick, seconds
    end: float  # last kick
    beat: float

    @property
    def bar(self) -> float:
        return 4 * self.beat

    @property
    def phrase(self) -> float:
        return _PHRASE_BEATS * self.beat


@dataclass(frozen=True)
class Colours:
    main: np.ndarray  # RGB 0..255: at the bead, and around the symbols
    hue: float  # degrees the painting's hue turns towards violet
    lively: float  # 0 in a break, 1 in a section
    ramp: np.ndarray | None = None  # (n, 3): the gradient, from near to far


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def loud_kicks(features: AudioFeatures) -> list[tuple[float, float]]:
    """(seconds, strength) of the kicks that carry the music."""
    out = []
    for time in features.kick_times:
        # Judged a moment after the hit, when the level has risen.
        index = min(int(time * features.fps) + 3, features.frames - 1)
        strength = float(gate(features.energy[index]))
        if strength > 0.2:
            out.append((float(time), strength))
    return out


def find_sections(features: AudioFeatures, gap_beats: float = _GAP_BEATS) -> list[Section]:
    """Runs of loud kicks; a silence longer than `gap_beats` ends one."""
    times = np.array([time for time, _ in loud_kicks(features)])
    if len(times) < _MIN_KICKS:
        return []
    gaps = np.diff(times)
    usual = np.median(gaps)
    out = []
    for run in np.split(times, np.nonzero(gaps > gap_beats * usual + 1e-6)[0] + 1):
        if len(run) < _MIN_KICKS:
            continue
        steps = np.diff(run)
        # Whole beats between kicks, so that missed kicks do not stretch the beat.
        beats = np.maximum(np.round(steps / usual), 1)
        out.append(Section(float(run[0]), float(run[-1]), float(steps.sum() / beats.sum())))
    return out


class ColourClock:
    """The colours of every frame, planned over the whole track."""

    def __init__(self, features: AudioFeatures, config: dict):
        self.sections = find_sections(features, config.get("gap_beats", _GAP_BEATS))
        times = np.arange(features.frames) / features.fps
        colour = np.zeros((features.frames, len(STATES)))
        colour[:, _CALM] = 1.0
        hue = colour.copy()
        swing = np.zeros((features.frames, 2))  # cosine and sine of the glide, by share
        for section in self.sections:
            # 0 is ice blue, 1 violet: a slow swing that turns round every eight bars.
            phrases = (np.clip(times, section.start, section.end) - section.start) / section.phrase
            violet = 0.5 - 0.5 * np.cos(np.pi * phrases)
            glide = np.zeros_like(colour)
            glide[:, _ICE], glide[:, _VIOLET] = 1 - violet, violet
            leave = 1 - smooth((times - section.end) / (config["release_bars"] * section.bar))
            turn = np.column_stack([np.cos(np.pi * phrases), np.sin(np.pi * phrases)])
            # The background starts with the motif and takes longer to get there.
            for shares, entry in ((colour, config["fade"]),
                                  (hue, config["hue_fade_bars"] * section.bar)):
                part = (smooth((times - section.start + _ENTRY_LEAD) / entry) * leave)[:, None]
                shares[:] = shares * (1 - part) + glide * part
                if shares is colour:
                    swing = swing * (1 - part) + turn * part
        self._colour, self._hue, self._swing = colour, hue, swing
        self._calm = np.array(config["calm"], float)  # at the bead, at the tip
        self._ice = np.array(config["ice"], float)
        self._violet = np.array(config["violet"], float)
        self._main = np.array([self._calm[0], self._ice, self._violet])
        self._turns = np.array([config["hue"][name] for name in STATES], float)
        self._flash = np.array(config["flash"], float)  # the loop of kick colours
        self._flash_bars = config["flash_bars"]
        self.lively = 1.0 - self._colour[:, _CALM]  # per frame

    def at(self, index: int) -> Colours:
        share = self._colour[index]
        return Colours(main=share @ self._main,
                       hue=float(self._hue[index] @ self._turns),
                       lively=float(1.0 - share[_CALM]),
                       ramp=self.along(index, _RAMP))

    def flash(self, time: float) -> np.ndarray:
        """The colour of a kick struck at `time`; the loop restarts with each section."""
        begun = [section for section in self.sections if time >= section.start - _ENTRY_LEAD]
        if not begun:
            return self._flash[0]
        count = len(self._flash)
        place = max(time - begun[-1].start, 0.0) / (self._flash_bars * begun[-1].bar) * count
        first = int(place)
        part = smooth(place - first)
        return ((1 - part) * self._flash[first % count]
                + part * self._flash[(first + 1) % count])

    def along(self, index: int, places: np.ndarray) -> np.ndarray:
        """(n, 3) colours at `places` on the motif: 0 at the bead, 1 at its tip."""
        calm, lively = self._colour[index, _CALM], self.lively[index]
        cosine, sine = self._swing[index]
        angle = np.pi * places
        # The violet share is half of 1 - cos(glide + angle), written out so it blends.
        violet = 0.5 * lively - 0.5 * (cosine * np.cos(angle) - sine * np.sin(angle))
        quiet = self._calm[0] + (self._calm[1] - self._calm[0]) * places[:, None]
        return (calm * quiet + (lively - violet)[:, None] * self._ice
                + violet[:, None] * self._violet)
