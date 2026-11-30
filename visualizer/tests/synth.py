"""Synthetic inputs for the tests."""
import numpy as np


def kick_track(seconds=10.0, sr=48000, period=0.4375, first=0.5):
    """Decaying 55 Hz hits at known times; returns (samples, times)."""
    samples = np.zeros(int(sr * seconds))
    times = np.arange(first, seconds - 0.4, period)
    t = np.arange(int(sr * 0.3)) / sr
    hit = 0.9 * np.sin(2 * np.pi * 55 * t) * np.exp(-t / 0.08) * np.minimum(1, t / 0.002)
    for start in times:
        i = int(round(start * sr))
        samples[i:i + len(hit)] += hit[: len(samples) - i]
    return samples, times
