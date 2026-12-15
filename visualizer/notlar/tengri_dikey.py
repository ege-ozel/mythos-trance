"""Vertical (9:16) Tengri Short: the wide scene's layers rearranged on a tall canvas.

    python visualizer/notlar/tengri_dikey.py            one still (at 200 s)
    python visualizer/notlar/tengri_dikey.py --video    about 20 s, whole bars, from the first kick after 183 s

Everything is written to visualizer/out/tengri/ (the temporary scene and images to its dikey/ folder).
"""
import copy
import json
import pathlib
import sys

import numpy as np

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from visualizer.audio import analyze_file  # noqa: E402
from visualizer.engine import Engine  # noqa: E402
from visualizer.render import encode, iter_frames  # noqa: E402
from visualizer.scene import load_scene  # noqa: E402

OUT = ROOT / "visualizer/out/tengri"
HERE = OUT / "dikey"
HERE.mkdir(parents=True, exist_ok=True)
W, H, G = 941, 1672, 1.6  # canvas, and how much the ground is enlarged
MID = 470

NAME = next((f"tengri_{t}" for t in ("derin",) if f"--{t}" in sys.argv), "tengri")  # trial scenes
SUFFIX = NAME.removeprefix("tengri")
config = json.loads((ROOT / f"visualizer/scenes/{NAME}.json").read_text(encoding="utf-8"))
if "camera" in config:
    config["camera"]["centre"] = [MID, 800]
Image.new("RGB", (W, H)).save(HERE / "bos.png")
config.update(canvas=[W, H], cover=str(HERE / "bos.png"),
              layers_dir=str(ROOT / "art/katmanlar/tengri"), bead=[MID, 1400],
              titles={"boxes": [{"circle": [MID, 1400, 43]}]})


def low(y):
    """A wide-canvas height near the bottom, on the tall canvas."""
    return round(H - G * (941 - y))


layers = {layer["name"]: layer for layer in config["layers"]}
layers["gok"].update(scale=2.0, target=[MID, H // 2])
tip_y = 1010
layers["nebula-sol"].update(scale=0.66, target=[round(MID - 24 - 0.66 * 540), round(tip_y - 0.66 * 375)])
layers["nebula-sag"].update(scale=0.66, target=[round(MID + 24 + 0.66 * 550), round(tip_y - 0.66 * 375)])
layers["goz"].update(scale=0.74, target=[MID, 540])
for name in ("dag-uzak", "bulutlar", "dag-orta", "dag-on"):
    layer = layers[name]
    layer["scale"] *= G
    layer["target"] = [MID, low(layer["target"][1])]
layers["dag-orta"]["effects"]["shimmer"]["below_y"] = low(740)
layers["sis-uzak"]["band"] = [low(640), low(720)]
layers["sis-yakin"]["band"] = [low(760), low(860)]
layers["tepe"].update(scale=0.92, target=[MID + 18, 1420])
layers["saman"].update(scale=0.30, target=[MID + 3, 1072 if SUFFIX else 1045])
for item in layers["semboller"]["items"]:
    x, y = item["at"]
    item["at"] = [round(MID + (x - 836) * 0.54), round(270 + (y - 147) * 1.55)]

top = layers["baslik"]
name = copy.deepcopy(top)
top.update(name="baslik-ust", erase=[[0, 300, 1672, 941]], scale=1.12, origin=[814, 62], target=[MID, 165])
name.update(erase=[[0, 0, 1672, 300]], scale=0.88, origin=[835, 790], target=[MID, 1270])
layers["ornament"].update(erase=[[0, 0, 1672, 810], [0, 810, 200, 941], [1470, 810, 1672, 941]],
                          scale=0.95, origin=[836, 885], target=[MID, 1400])
config["layers"].insert(config["layers"].index(layers["ornament"]), name)

# the mountain's foot is stretched down to the bottom of the tall frame
src = Image.open(ROOT / "art/katmanlar/tengri/08-tepe.png").convert("RGB")
w, h = src.size
cut, extra = h - 170, round((H - 1420) / 0.92) + 30
tall = Image.new("RGB", (w, h + extra))
tall.paste(src.crop((0, 0, w, cut)), (0, 0))
tall.paste(src.crop((0, cut, w, h)).resize((w, h - cut + extra), Image.LANCZOS), (0, cut))
tall.save(HERE / "tepe_uzun.png")
layers["tepe"]["file"] = str(HERE / "tepe_uzun.png")

scene_path = HERE / "tengri_dikey.json"
scene_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

audio = pathlib.Path("D:/Titled Projekts/ab-Youtuber/MYTHOLOGY/Turkish Mythology/1.Tengri.wav")
features = analyze_file(audio)
with Engine(load_scene(scene_path), size=(1080, 1920)) as engine:
    engine.intro_seconds = 4.0
    if "--video" in sys.argv:
        bar = 4 * float(np.median(np.diff(features.kick_times)))
        first = round(float(features.kick_times[features.kick_times >= 183][0]) * features.fps)
        count = round(round(20 / bar) * bar * features.fps)
        out = OUT / f"tengri_short{SUFFIX}.mp4"
        encode(iter_frames(engine, features, first, count), out, audio, first / features.fps,
               count / features.fps, size=(1080, 1920), fps=features.fps)
    else:
        out = OUT / f"tengri_dikey_still{SUFFIX}.png"
        Image.fromarray(next(iter_frames(engine, features, round(200 * features.fps), 1))).save(out)
print(out)
