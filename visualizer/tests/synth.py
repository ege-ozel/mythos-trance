"""Synthetic inputs for the tests."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from visualizer.audio import SPECTRUM_BANDS, AudioFeatures

SCREEN = (0, 255, 0)
BEAT = 60.0 / 137.0


def song(seconds, runs, loudness=1.0, skip=(), grid=0.0, fps=30):
    """Features of a made-up song: `runs` of (start second, kick count) on the beat."""
    times = [start + n * BEAT for start, count in runs for n in range(count) if n not in skip]
    times = np.array(times, float)
    if grid:  # detected kick times come on a coarse grid
        times = np.round(times / grid) * grid
    frames = int(seconds * fps)
    now = np.arange(frames) / fps
    age = np.full(frames, 1000.0)
    for time in times:
        after = now >= time - 0.5 / fps
        age[after] = np.maximum(now[after] - time, 0.0)
    return AudioFeatures(fps=fps, kick=np.exp(-age / 0.12), kick_age=age,
                         bass=np.full(frames, 0.5), energy=np.full(frames, float(loudness)),
                         spectrum=np.full((frames, SPECTRUM_BANDS), 0.5, np.float32),
                         kick_times=times, drive=now.copy())


def colour_config():
    return {"calm": [[110, 88, 220], [72, 70, 175]], "ice": [110, 150, 255],
            "violet": [175, 105, 250], "flash": [[40, 240, 220], [80, 150, 255], [205, 90, 255], [80, 150, 255]],
            "flash_bars": 4,
            "hue": {"calm": 12, "ice": 0, "violet": 25}, "fade": 0.9, "hue_fade_bars": 1,
            "release_bars": 1}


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
    """A small layered scene on a 320x180 canvas."""
    return {
        "canvas": [320, 180],
        "layers_dir": ".",
        "cover": "cover.png",
        "layers": [
            {"name": "sky", "file": "sky.png", "key": "opaque", "scale": 1.1,
             "origin": [160, 90], "target": [160, 90],
             "motions": [{"kind": "sway", "degrees": 2, "period": 40}],
             "effects": {"twinkle": 0.35}},
            {"name": "symbols", "extract": "symbols",
             "items": [{"at": [60, 60], "radius": 16,
                        "motions": [{"kind": "spin", "turn": 24}]}]},
            {"name": "glow", "file": "glow.png", "key": "black", "blend": "screen", "scale": 1.0,
             "origin": [50, 50], "target": [160, 70],
             "closed": {"file": "closed.png", "optional": True},
             "effects": {"blink": {"center": [50, 50], "radius": [30, 20]}}},
            {"name": "haze", "kind": "mist", "band": [110, 130], "opacity": 0.2},
            {"name": "bird", "kind": "flyer", "file": "bird.png", "key": "green",
             "optional": True, "scale": 0.5, "sprites": 4,
             "path": {"from": [-30, 90], "to": [350, 90], "bob": 5}},
            {"name": "ground", "file": "ground.png", "key": "green", "scale": 1.0,
             "origin": [160, 180], "target": [160, 180],
             "motions": [{"kind": "drift", "x": 6, "period": 8}]},
            {"name": "figure", "file": "figure.png", "key": "green", "scale": 1.0,
             "origin": [20, 60], "target": [250, 140], "follow": "ground"},
        ],
        "titles": {"boxes": [[90, 5, 230, 35]]},
        "anchors": {"eye": {"layer": "glow", "at": [50, 50]},
                    "staff": {"layer": "figure", "at": [20, 5]}},
        "iris_radius": 12,
        "bead": [160, 165],
        "spectrum": {"inner": 10, "outer": 100, "half_height": 8},
        "accents": {"kick_glow": 0.6, "ring_speed": 900, "ring_reach": 520,
                    "ring_opacity": 0.5, "staff_glow": 0.45, "sparks": 1.0},
    }


def write_scene(directory) -> Path:
    """Write the layer images, the cover and the JSON; return the JSON path."""
    directory = Path(directory)
    rng = np.random.default_rng(5)

    sky = np.full((180, 320, 3), (20, 30, 70), np.uint8)
    for x, y in rng.integers((4, 4), (316, 100), (40, 2)):
        sky[y:y + 2, x:x + 2] = 200
    Image.fromarray(sky).save(directory / "sky.png")

    for name, colour in (("glow.png", (60, 90, 220)), ("closed.png", (200, 60, 60))):
        image = Image.new("RGB", (100, 100))
        draw = ImageDraw.Draw(image)
        draw.ellipse((22, 32, 78, 68), fill=colour)
        draw.rectangle((44, 38, 48, 50), fill=(250, 250, 250))
        image.save(directory / name)

    image = Image.new("RGB", (320, 180), SCREEN)
    ImageDraw.Draw(image).polygon([(0, 140), (100, 120), (200, 150), (320, 125),
                                   (320, 180), (0, 180)], fill=(30, 40, 60))
    image.save(directory / "ground.png")

    image = Image.new("RGB", (40, 60), SCREEN)
    ImageDraw.Draw(image).rectangle((12, 4, 28, 59), fill=(70, 40, 140))
    image.save(directory / "figure.png")

    image = Image.new("RGB", (240, 60), SCREEN)
    draw = ImageDraw.Draw(image)
    for i in range(4):
        draw.polygon([(10 + i * 60, 40), (45 + i * 60, 40), (25 + i * 60, 4 + i * 7)],
                     fill=(90, 90, 200))
    image.save(directory / "bird.png")

    cover = np.full((180, 320, 3), 12, np.uint8)
    cover[59:62, 48:73] = 235
    cover[48:73, 59:62] = 235
    cover[10:30, 100:220] = (230, 225, 240)
    Image.fromarray(cover).save(directory / "cover.png")

    path = directory / "scene.json"
    path.write_text(json.dumps(scene_config()), encoding="utf-8")
    return path
