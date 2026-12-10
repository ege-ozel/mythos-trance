"""Whole-track analysis: one set of reactive values per video frame."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d

SPECTRUM_BANDS = 48
PULSES = 6  # kicks a frame remembers, the latest included

_NO_KICK_AGE = 1000.0
_KICK_DECAY = 0.12
_KICK_RISE = 2.0  # level just after a hit, against the quietest moment just before it
_FFT_SIZE = 4096
_SPECTRUM_RANGE_DB = 48.0
_SPECTRUM_FALL = 0.82
_FLOOR = 1e-6


@dataclass(frozen=True)
class FrameFeatures:
    kick: float
    kick_age: float
    bass: float
    energy: float
    spectrum: np.ndarray
    drive: float = 0.0  # seconds of loud music so far
    surge: float = 0.0  # seconds of eight bar surges so far (motion.surges)
    frenzy: float = 0.0  # beats of the most energetic section so far (motion.frenzies)
    passages: float = 0.0  # section starts passed so far, each eased over the bar before it
    burst: float = 0.0  # 1 for about two seconds at each section start, eased in and out (motion.bursts)
    swing: float = 0.0  # the same count, each a swell: speed up over two bars before the start, down over six after (motion.passages)
    earlier_kicks: tuple = ()  # ages of the kicks before the latest, newest first
    intensity: float = 0.0  # how loud the music is now against the track's own range, 0..1
    heat: float = 0.0  # seconds of that intensity so far: a turn that quickens with it integrates this
    rush: float = 0.0  # beats of full-speed ring turning so far (motion.rushes)
    summit: float = 0.0  # 1 through the song's biggest peak, eased in and out (motion.summits)
    slow: float = 0.0  # intensity averaged over several seconds, for changes that must not jump


def gate(energy):
    """0 in quiet passages, 1 in loud ones; every reaction to the music goes through it."""
    x = np.clip((np.asarray(energy) - 0.35) / 0.35, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


@dataclass(frozen=True)
class AudioFeatures:
    fps: int
    kick: np.ndarray
    kick_age: np.ndarray
    bass: np.ndarray
    energy: np.ndarray
    spectrum: np.ndarray
    kick_times: np.ndarray
    drive: np.ndarray
    loudness: np.ndarray | None = None  # level of the whole band, per frame
    intensity: np.ndarray | None = None  # short-term loudness (K-weighted, 3 s) in the track's own range, 0..1
    heat: np.ndarray | None = None  # running total of intensity, in seconds

    @property
    def frames(self) -> int:
        return len(self.kick)

    def at(self, index: int) -> FrameFeatures:
        time = index / self.fps
        struck = int(np.searchsorted(self.kick_times, time + 0.5 / self.fps, side="right"))
        before = self.kick_times[max(struck - PULSES, 0):max(struck - 1, 0)][::-1]
        return FrameFeatures(float(self.kick[index]), float(self.kick_age[index]),
                             float(self.bass[index]), float(self.energy[index]),
                             self.spectrum[index], float(self.drive[index]),
                             earlier_kicks=tuple(float(max(time - at, 0.0)) for at in before),
                             intensity=0.0 if self.intensity is None else float(self.intensity[index]),
                             heat=0.0 if self.heat is None else float(self.heat[index]))


def analyze(samples: np.ndarray, sample_rate: int, fps: int = 30) -> AudioFeatures:
    mono = np.asarray(samples, dtype=np.float64)
    if mono.ndim == 2:
        mono = mono.mean(axis=1)
    frames = -(-len(mono) * fps // sample_rate)

    kick_times = _detect_kicks(mono, sample_rate)
    kick_age = _kick_ages(kick_times, frames, fps)
    rms = _frame_rms(_bandpass(mono, sample_rate, 110, 300), sample_rate, fps, frames)

    energy = _normalise(uniform_filter1d(rms, int(round(1.5 * fps)), mode="nearest"), 90)
    loud = short_term_loudness(mono, sample_rate, fps, frames)
    intensity = _intensity(loud)
    return AudioFeatures(
        fps=fps,
        kick=np.exp(-kick_age / _KICK_DECAY),
        kick_age=kick_age,
        bass=_normalise(_follow(rms, fps, attack=0.03, release=0.2), 98),
        energy=energy,
        spectrum=_spectrum(mono, sample_rate, fps, frames),
        kick_times=kick_times,
        drive=np.cumsum(gate(energy)) / fps,
        loudness=_frame_rms(mono, sample_rate, fps, frames),
        intensity=intensity,
        heat=np.cumsum(intensity) / fps,
    )


def analyze_file(path: Path, fps: int = 30) -> AudioFeatures:
    samples, sample_rate = sf.read(path, dtype="float64", always_2d=True)
    return analyze(samples, sample_rate, fps)


def _k_weighted(mono: np.ndarray, sample_rate: int) -> np.ndarray:
    """The signal as loudness meters hear it (ITU-R BS.1770): a high shelf, then a high pass."""
    def biquad(kind: str, f0: float, gain_db: float, q: float):
        a = 10.0 ** (gain_db / 40.0)
        w = 2.0 * np.pi * f0 / sample_rate
        alpha = np.sin(w) / (2.0 * q)
        cos = np.cos(w)
        if kind == "shelf":
            root = 2.0 * np.sqrt(a) * alpha
            b = [a * ((a + 1) + (a - 1) * cos + root), -2 * a * ((a - 1) + (a + 1) * cos),
                 a * ((a + 1) + (a - 1) * cos - root)]
            d = [(a + 1) - (a - 1) * cos + root, 2 * ((a - 1) - (a + 1) * cos),
                 (a + 1) - (a - 1) * cos - root]
        else:
            b = [(1 + cos) / 2, -(1 + cos), (1 + cos) / 2]
            d = [1 + alpha, -2 * cos, 1 - alpha]
        return np.array([*b, *d]) / d[0]
    sos = np.array([biquad("shelf", 1681.974450955533, 3.999843853973347, 0.7071752369554196),
                    biquad("pass", 38.13547087602444, 0.0, 0.5003270373238773)])
    return signal.sosfilt(sos, mono)


def short_term_loudness(mono: np.ndarray, sample_rate: int, fps: int, frames: int,
                        window: float = 3.0) -> np.ndarray:
    """LUFS (up to a constant) per frame over `window` seconds centred on the frame."""
    power = _k_weighted(mono, sample_rate) ** 2
    total = np.concatenate([[0.0], np.cumsum(power)])
    centre = np.arange(frames) * sample_rate // fps
    first = np.clip(centre - int(window * sample_rate / 2), 0, len(power))
    last = np.clip(centre + int(window * sample_rate / 2), 0, len(power))
    mean = (total[last] - total[first]) / np.maximum(last - first, 1)
    return -0.691 + 10.0 * np.log10(np.maximum(mean, 1e-12))


def _intensity(loudness: np.ndarray) -> np.ndarray:
    """0 at the track's quieter quarter, 1 at its loudest few percent, eased between."""
    low, high = np.percentile(loudness, [25, 97])
    x = np.clip((loudness - low) / max(high - low, 1e-6), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _bandpass(mono: np.ndarray, sample_rate: int, low: float, high: float) -> np.ndarray:
    sos = signal.butter(4, [low, high], "bandpass", fs=sample_rate, output="sos")
    return signal.sosfiltfilt(sos, mono)


def _detect_kicks(mono: np.ndarray, sample_rate: int) -> np.ndarray:
    hop = sample_rate // 200  # 5 ms
    band = _bandpass(mono, sample_rate, 35, 70)
    power = uniform_filter1d(band * band, int(sample_rate * 0.01), mode="constant")
    envelope = np.sqrt(np.maximum(power[::hop], 0.0))
    onset = np.maximum(0.0, np.diff(envelope, prepend=0.0))
    threshold = max(0.3 * np.percentile(onset, 99),
                    0.10 * np.percentile(envelope, 98), 1e-4)
    rate = sample_rate / hop
    struck = _struck(onset, envelope, threshold, rate)
    peaks, _ = signal.find_peaks(struck, height=threshold, distance=int(np.ceil(0.34 * rate)))
    return peaks * hop / sample_rate


def _struck(onset: np.ndarray, envelope: np.ndarray, threshold: float,
            rate: float) -> np.ndarray:
    """Onsets where the level jumps, not the ripple of a sustained bass note."""
    after, before = int(round(0.1 * rate)), int(round(0.2 * rate))
    candidates, _ = signal.find_peaks(onset, height=threshold)
    kept = np.zeros_like(onset)
    for i in candidates:
        loudest = envelope[i:i + after].max()
        quietest = envelope[max(i - before, 0):i + 1].min()
        if loudest >= _KICK_RISE * quietest:
            kept[i] = onset[i]
    return kept


def _kick_ages(kick_times: np.ndarray, frames: int, fps: int) -> np.ndarray:
    times = np.arange(frames) / fps
    latest = np.searchsorted(kick_times, times + 0.5 / fps, side="right") - 1
    ages = np.full(frames, _NO_KICK_AGE)
    started = latest >= 0
    ages[started] = np.maximum(times[started] - kick_times[latest[started]], 0.0)
    return ages


def _frame_rms(band: np.ndarray, sample_rate: int, fps: int, frames: int) -> np.ndarray:
    edges = np.minimum(np.arange(frames + 1) * sample_rate // fps, len(band))
    total = np.concatenate([[0.0], np.cumsum(band * band)])
    counts = np.maximum(np.diff(edges), 1)
    return np.sqrt(np.maximum(np.diff(total[edges]), 0.0) / counts)


def _follow(values: np.ndarray, fps: int, attack: float, release: float) -> np.ndarray:
    rise, fall = np.exp(-1.0 / (fps * attack)), np.exp(-1.0 / (fps * release))
    out = np.empty_like(values)
    level = 0.0
    for i, value in enumerate(values):
        keep = rise if value > level else fall
        level = value + (level - value) * keep
        out[i] = level
    return out


def _normalise(values: np.ndarray, percentile: float) -> np.ndarray:
    return np.clip(values / max(np.percentile(values, percentile), _FLOOR), 0.0, 1.0)


def _spectrum(mono: np.ndarray, sample_rate: int, fps: int, frames: int) -> np.ndarray:
    edges = np.geomspace(40.0, 14000.0, SPECTRUM_BANDS + 1) * _FFT_SIZE / sample_rate
    bins = _FFT_SIZE // 2 + 1
    first = np.minimum(np.floor(edges[:-1]).astype(int), bins - 1)
    last = np.minimum(np.maximum(np.ceil(edges[1:]).astype(int), first + 1), bins)
    window = np.hanning(_FFT_SIZE)
    padded = np.pad(mono, _FFT_SIZE)

    levels = np.empty((frames, SPECTRUM_BANDS))
    for i in range(frames):
        start = i * sample_rate // fps + _FFT_SIZE // 2  # window centred on the frame
        power = np.abs(np.fft.rfft(padded[start:start + _FFT_SIZE] * window)) ** 2
        total = np.concatenate([[0.0], np.cumsum(power)])
        levels[i] = np.sqrt(np.maximum(total[last] - total[first], 0.0) / (last - first))

    reference = max(np.percentile(levels, 99.5), _FLOOR)
    decibels = 20.0 * np.log10(np.maximum(levels, 1e-12) / reference)
    values = np.clip(1.0 + decibels / _SPECTRUM_RANGE_DB, 0.0, 1.0)
    for i in range(1, frames):
        values[i] = np.maximum(values[i], values[i - 1] * _SPECTRUM_FALL)
    return values.astype(np.float32)
