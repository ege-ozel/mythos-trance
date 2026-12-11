"""How layers move and when scene events happen: pure functions of time and audio."""
from dataclasses import dataclass

import numpy as np

from visualizer.audio import AudioFeatures, FrameFeatures, gate
from visualizer.colours import Section, find_sections, smooth
from visualizer.looks import steady_from

_TAU = 2.0 * np.pi
_BLINK_CLOSE, _BLINK_SHUT, _BLINK_OPEN = 0.14, 0.07, 0.14
_WING_BEAT = 1.2  # seconds for wings to come down to level and rise again
_GLIDE_EASE = 0.8  # seconds to settle into the glide, and to leave it
_SURGE_BARS, _SURGE_UP, _SURGE_DOWN = 8, 2, 4  # how often; beats rising and falling
_RUSH_UP, _RUSH_DOWN = 8, 2  # bars over which a ring gathers speed before a steady kick, and loses it after


@dataclass(frozen=True)
class Pose:
    dx: float = 0.0
    dy: float = 0.0
    scale: float = 1.0
    angle: float = 0.0  # degrees, clockwise on screen
    squeeze: float = 1.0  # horizontal, for turning charms
    brightness: float = 1.0
    tilt: float = 1.0  # height of the turning plane over its width: a tilted disc spins along its ellipse


@dataclass(frozen=True)
class Flight:
    progress: float  # 0 entering, 1 gone
    wings: float  # 0 raised .. 1 level, through all the poses of the sprite
    bob: float  # -1..1


def bloom(time: float, motion: dict) -> float:
    """Size of something opening like a bud: nothing before `after`, grown over `seconds`.

    With `every`, it draws back to `bud` of its size over four seconds at that interval
    and opens again.
    """
    since = time - motion.get("after", 0.0)
    if since <= 0.0:
        return 0.001
    grow = motion["seconds"]
    every = motion.get("every", 0.0)
    low = 0.001
    if every and since >= every:
        since %= every
        low = motion.get("bud", 0.4)
        if since < 4.0:  # drawing back
            return float(1.0 - (1.0 - low) * smooth(since / 4.0))
        since -= 4.0
    share = min(since / grow, 1.0)
    # A little past full size, then settling, as a bud springs open.
    opened = 1.0 + 2.2 * (share - 1.0) ** 3 + 1.2 * (share - 1.0) ** 2
    return float(max(low + (1.0 - low) * opened, 0.001))


def pose(motions: list[dict], time: float, features: FrameFeatures) -> Pose:
    """Combine a layer's motions: offsets and angles add, scales multiply."""
    dx = dy = angle = 0.0
    scale = squeeze = brightness = tilt = 1.0
    loud = float(gate(features.energy))
    for motion in motions:
        kind = motion.get("kind")
        turn = _TAU * (time / motion.get("period", 1.0) + motion.get("phase", 0.0))
        if kind == "drift":
            dx += motion.get("x", 0.0) * np.sin(turn)
            dy += motion.get("y", 0.0) * np.sin(turn)
        elif kind == "breathe":
            scale *= 1.0 + motion["amount"] * np.sin(turn)
        elif kind == "bloom":
            scale *= bloom(time, motion)
        elif kind == "sway":
            angle += motion["degrees"] * np.sin(turn)
        elif kind == "spin":
            boost = motion.get("boost", 0.0)
            # "surge" is how many times faster than in a loud passage it turns at the peak.
            extra = (motion.get("surge", 1.0) - 1.0) * (1.0 + boost) * features.surge
            if "turn" in motion:  # seconds a turn; without it only the passage turns count
                angle += 360.0 * (time + boost * features.drive + extra) / motion["turn"]
                if "fast_turn" in motion:
                    # Quickens with the music's loudness: `turn` seconds a turn when calm,
                    # `fast_turn` at the loudest. It adds up the speed, so the angle never jumps.
                    angle += 360.0 * (1.0 / motion["fast_turn"] - 1.0 / motion["turn"]) * features.heat
            # "frenzy": whole turns a beat through the song's most energetic section.
            angle += 360.0 * motion.get("frenzy", 0.0) * features.frenzy
            # "passage": degrees it turns at every section start, over the bar before it.
            angle += motion.get("passage", 0.0) * features.passages
            # "swing": degrees it turns around every section start, with its speed rising over two bars before it and
            # falling over six after: quickens before the start, eases back slowly.
            angle += motion.get("swing", 0.0) * features.swing
            tilt = motion.get("tilt", tilt)
        elif kind == "rush":  # extra turning, `degrees` a beat while the kick runs steadily
            angle += motion["degrees"] * features.rush
        elif kind == "flip":
            extra = (motion.get("surge", 1.0) - 1.0) * features.surge
            width = np.cos(turn + _TAU * extra / motion.get("period", 1.0))
            squeeze *= np.copysign(max(abs(width), 0.04), width)
            brightness *= min(max(abs(width) - 0.05, 0.0) / 0.35, 1.0)
        elif kind == "swivel":  # a hint of turning about the upright axis
            squeeze *= 1.0 - motion["amount"] * (1.0 - np.cos(turn)) / 2
        elif kind == "bass_lift":
            dy -= motion["px"] * features.bass * loud
        elif kind == "kick_flare":
            brightness *= 1.0 + motion["amount"] * features.kick * loud
        elif kind == "energy_glow":
            brightness *= 1.0 + motion["amount"] * loud
        else:
            raise ValueError(f"unknown motion kind '{kind}'")
    return Pose(float(dx), float(dy), float(scale), float(angle), float(squeeze), float(brightness),
                float(tilt))


def rushes(sections: list[Section], features: AudioFeatures) -> np.ndarray:
    """Per frame, the beats of full-speed turning so far.

    The speed gathers through a build-up, holds while the kick runs steadily and
    eases off after the section, so a ring that turns by it never jumps.
    """
    times = np.arange(features.frames) / features.fps
    speed = np.zeros(features.frames)  # beats a second
    previous = 0.0
    for section in sections:
        drop = steady_from(section, features.kick_times)
        start = max(drop - _RUSH_UP * section.bar, previous)
        rising = np.clip((times - start) / max(drop - start, 1e-6), 0, 1) ** 2
        falling = 1 - smooth((times - section.end) / (_RUSH_DOWN * section.bar))
        speed = np.maximum(speed, rising * falling / section.beat)
        previous = section.end
    return np.cumsum(speed) / features.fps


def summits(features: AudioFeatures) -> np.ndarray:
    """Per frame, 0..1: the run of kicks with the loudest music, in and out over four bars.

    The runs are the unbroken ones, however long a gap the scene's own sections allow.
    """
    sections = find_sections(features) if features.intensity is not None else []
    if not sections:
        return np.zeros(features.frames)
    fps = features.fps
    top = max(sections, key=lambda s: float(features.intensity[int(s.start * fps):int(s.end * fps) + 1].mean()))
    times = np.arange(features.frames) / fps
    fade = 4 * top.bar
    return smooth((times - top.start) / fade + 0.5) * (1 - smooth((times - top.end) / fade + 0.5))


def surges(sections: list[Section], frames: int, fps: int) -> np.ndarray:
    """Per frame, the seconds of surge so far.

    The surge rises from 0 to 1 over the last two beats of every eight bars of a
    section and dies away over the next bar.
    """
    times = np.arange(frames) / fps
    level = np.zeros(frames)
    for section in sections:
        phrase = _SURGE_BARS * 4 * section.beat
        # The last mark falls a beat after the section's last kick.
        for number in range(1, int((section.end + 1.5 * section.beat - section.start)
                                   // phrase) + 1):
            since = times - (section.start + number * phrase)
            rise = smooth(1 + since / (_SURGE_UP * section.beat))
            fall = 1 - smooth(since / (_SURGE_DOWN * section.beat))
            level = np.maximum(level, np.where(since < 0, rise, fall))
    return np.cumsum(level) / fps


def passages(sections: list[Section], frames: int, fps: int,
             ease_bars: tuple[float, float] | None = None) -> np.ndarray:
    """Per frame, how many sections have begun: each counts in over the bar before its start.

    With `ease_bars` (up, down) each counts in as a swell instead: its speed rises over
    `up` bars before the start and falls back over `down` bars after it, so a turn that
    adds degrees per section quickens and eases off gradually around the start.
    """
    times = np.arange(frames) / fps
    count = np.zeros(frames)
    for section in sections:
        if ease_bars:
            up, down = (bars * section.bar for bars in ease_bars)
            speed = smooth((times - section.start) / up + 1) * (1 - smooth((times - section.start) / down))
            total = np.cumsum(speed) / fps
            count += total / max(total[-1], 1e-9)
        else:
            count += smooth((times - section.start) / section.bar + 1)
    return count


def bursts(sections: list[Section], frames: int, fps: int) -> np.ndarray:
    """Per frame, 0..1: a flash at each section start, in just before it and out about two seconds after."""
    times = np.arange(frames) / fps
    level = np.zeros(frames)
    for section in sections:
        since = times - section.start
        level = np.maximum(level, smooth((since + 0.3) / 0.4) * (1 - smooth((since - 1.5) / 0.5)))
    return level


def loudest(sections: list[Section], features: AudioFeatures) -> Section | None:
    """The section with the highest mean energy."""
    if not sections:
        return None
    fps = features.fps
    loudness = [float(features.energy[int(s.start * fps):max(int(s.end * fps), int(s.start * fps) + 1)]
                      .mean()) for s in sections]
    return sections[int(np.argmax(loudness))]


def frenzies(sections: list[Section], features: AudioFeatures) -> np.ndarray:
    """Per frame, the beats of frenzy so far: through the loudest section, in and out over a bar."""
    frames, fps = features.frames, features.fps
    top = loudest(sections, features)
    if top is None:
        return np.zeros(frames)
    times = np.arange(frames) / fps
    level = smooth((times - top.start) / top.bar) * (1 - smooth((times - top.end) / top.bar))
    return np.cumsum(level / top.beat) / fps


def blink_closure(features: AudioFeatures, min_gap: float = 12.0) -> np.ndarray:
    """Per frame, how closed the eye is. Blinks happen only in calm passages."""
    fps = features.fps
    length = int(np.ceil((_BLINK_CLOSE + _BLINK_SHUT + _BLINK_OPEN) * fps))
    since = np.arange(length) / fps
    shape = np.clip(np.minimum(since / _BLINK_CLOSE,
                               (_BLINK_CLOSE + _BLINK_SHUT + _BLINK_OPEN - since) / _BLINK_OPEN),
                    0.0, 1.0)
    out = np.zeros(features.frames)
    next_allowed, count = int(min_gap / 2 * fps), 0
    for i in range(features.frames - length):
        if i >= next_allowed and np.all(features.energy[i:i + length] < 0.35):
            out[i:i + length] = shape
            count += 1
            # Uneven gaps, so the blinking never sounds like a clock.
            next_allowed = i + int(np.ceil((min_gap + 6.0 * ((count * 0.618) % 1.0)) * fps))
    return out


def flights(features: AudioFeatures, every: float = 45.0,
            duration: float = 14.0) -> list[tuple[float, float]]:
    """(start, end) seconds of the eagle's passes; each falls in a break."""
    fps = features.fps
    total = features.frames / fps
    length = int(round(duration * fps))
    passes, next_allowed = [], 8.0
    for i in range(features.frames):
        start = i / fps
        if start + duration > total:
            break
        if (start >= next_allowed and features.energy[i] < 0.5
                and features.energy[i:i + length].mean() < 0.5):
            passes.append((start, start + duration))
            next_allowed = start + every
    return passes


def flight_at(passes: list[tuple[float, float]], time: float) -> Flight | None:
    for start, end in passes:
        if start <= time <= end:
            progress = (time - start) / (end - start)
            beat = 0.5 - 0.5 * np.cos(_TAU * (time - start) / _WING_BEAT)
            # The glide is the middle third of the pass; wings settle level for it and leave it.
            into, out = start + (end - start) / 3, start + 2 * (end - start) / 3
            settled = smooth((time - into) / _GLIDE_EASE + 1) * smooth((out - time) / _GLIDE_EASE + 1)
            return Flight(progress, float(beat + (1.0 - beat) * settled),
                          float(np.sin(_TAU * 1.5 * progress)))
    return None
