"""How layers move and when scene events happen: pure functions of time and audio."""
from dataclasses import dataclass

import numpy as np

from visualizer.audio import AudioFeatures, FrameFeatures, gate

_TAU = 2.0 * np.pi
_BLINK_CLOSE, _BLINK_SHUT, _BLINK_OPEN = 0.14, 0.07, 0.14
_WING_CYCLE = (0, 1, 2, 3, 2, 1)
_WING_RATE = 5.0
_GLIDE_FRAME = 2


@dataclass(frozen=True)
class Pose:
    dx: float = 0.0
    dy: float = 0.0
    scale: float = 1.0
    angle: float = 0.0  # degrees, clockwise on screen
    squeeze: float = 1.0  # horizontal, for turning charms
    brightness: float = 1.0


@dataclass(frozen=True)
class Flight:
    progress: float  # 0 entering, 1 gone
    frame: int  # wing pose
    bob: float  # -1..1


def pose(motions: list[dict], time: float, features: FrameFeatures) -> Pose:
    """Combine a layer's motions: offsets and angles add, scales multiply."""
    dx = dy = angle = 0.0
    scale = squeeze = brightness = 1.0
    loud = float(gate(features.energy))
    for motion in motions:
        kind = motion.get("kind")
        turn = _TAU * (time / motion.get("period", 1.0) + motion.get("phase", 0.0))
        if kind == "drift":
            dx += motion.get("x", 0.0) * np.sin(turn)
            dy += motion.get("y", 0.0) * np.sin(turn)
        elif kind == "breathe":
            scale *= 1.0 + motion["amount"] * np.sin(turn)
        elif kind == "sway":
            angle += motion["degrees"] * np.sin(turn)
        elif kind == "spin":
            angle += 360.0 * (time + motion.get("boost", 0.0) * features.drive) / motion["turn"]
        elif kind == "flip":
            width = np.cos(turn)
            squeeze *= np.copysign(max(abs(width), 0.04), width)
            brightness *= min(max(abs(width) - 0.05, 0.0) / 0.35, 1.0)
        elif kind == "bass_lift":
            dy -= motion["px"] * features.bass * loud
        elif kind == "kick_flare":
            brightness *= 1.0 + motion["amount"] * features.kick * loud
        elif kind == "energy_glow":
            brightness *= 1.0 + motion["amount"] * loud
        else:
            raise ValueError(f"unknown motion kind '{kind}'")
    return Pose(float(dx), float(dy), float(scale), float(angle), float(squeeze), float(brightness))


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
            gliding = 1 / 3 <= progress < 2 / 3
            beat = _WING_CYCLE[int((time - start) * _WING_RATE) % len(_WING_CYCLE)]
            return Flight(progress, _GLIDE_FRAME if gliding else beat,
                          float(np.sin(_TAU * 1.5 * progress)))
    return None
