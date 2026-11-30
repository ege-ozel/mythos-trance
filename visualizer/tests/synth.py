"""Synthetic inputs for the tests."""
import json
from pathlib import Path

import numpy as np
from PIL import Image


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


def scene_config():
    """Config for the synthetic 836x470 scene, in source pixels."""
    return {
        "image": "art.png",
        "source_size": [836, 470],
        "points": {"eye": [418, 180], "iris_radius": 40, "staff": [430, 300], "bead": [418, 430]},
        "masks": {
            "title_boxes": [[100, 10, 736, 70], [250, 390, 590, 455]],
            "title_threshold": 0.35,
            "nebula": [[[60, 80], [776, 80], [776, 420], [60, 420]]],
            "sky": [[0, 0], [836, 0], [836, 300], [0, 300]],
            "fog": [[0, 310], [836, 310], [836, 380], [0, 380]],
            "keep_eye": {"center": [418, 180], "radius": [100, 50]},
            "keep_figure": [[390, 270], [470, 270], [480, 380], [380, 380]],
        },
        "spectrum": {"inner": 26, "outer": 260, "half_height": 15},
        "effects": {
            "flow_px": 3.0, "bass_flow_px": 6.0, "bass_glow": 0.22, "star_twinkle": 0.35,
            "eye_breath": 0.08, "breath_period": 7.0, "fog_opacity": 0.18, "kick_glow": 0.45,
            "ring_speed": 900, "ring_reach": 520, "ring_opacity": 0.35, "staff_glow": 0.3,
        },
    }


def write_scene(directory) -> Path:
    """Write a dark picture with one bright block in the top title box, plus its JSON."""
    directory = Path(directory)
    image = np.full((470, 836, 3), 20, dtype=np.uint8)
    image[25:55, 300:360] = 230
    Image.fromarray(image).save(directory / "art.png")
    path = directory / "scene.json"
    path.write_text(json.dumps(scene_config()), encoding="utf-8")
    return path
