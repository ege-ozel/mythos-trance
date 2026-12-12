"""Kuyaş'ın mavi dünyası: nötron yıldızı gelince gök, bulutlar, dağlar, küreler ve Kuyaş maviye geçer.

Her altın katmanın `<ad>-mavi.png` kopyasını yazar ve sahneye ekler (summit show). Katı katmanlarda altın
altta opak kalır, mavi üstüne gelir; ışık katmanlarında altın çekilir (summit hide). Mavi yıldızdan dışarı
dalga gibi yayılır (effects.wave), dönüşte yıldıza çekilir. Altın ışınlar küçülerek yıldıza çekilir ve söner
(effects.shrink). Başlık ve süs altın kalır.
Çalıştır: python visualizer/notlar/kuyas_mavi.py
"""
import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.assets import load_layer

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "art" / "katmanlar" / "kuyas"
SCENE = ROOT / "visualizer" / "scenes" / "kuyas.json"
LAYERS = ("gok", "isima", "bulutlar", "daglar", "on-bulut-sol", "on-bulut-sag", "kuyas-sonuk", "kuyas")
STOPS = (0, .2, .45, .72, 1)
RGB = np.array([(2, 4, 16), (9, 24, 66), (30, 80, 160), (105, 170, 235), (238, 250, 255)], "f4")
STAR = [830, 360]  # canvas point the blue spreads from
GAMMA = {"gok": 1.1, "kuyas-sonuk": 0.9, "kuyas": 0.9}


def blue(rgb, gamma):
    light = (rgb.astype("f4") @ np.array([.299, .587, .114], "f4") / 255) ** gamma
    return np.stack([np.interp(light, STOPS, RGB[:, i]) for i in range(3)], -1)


def paint(layer):
    name = layer["name"]
    art = load_layer(DIR / layer["file"], layer["key"]).astype("f4")
    alpha = art[..., 3]
    colour = np.minimum(art[..., :3] * 255 / np.maximum(alpha[..., None], 1), 255)
    out = blue(colour, GAMMA.get(name, 1.05))
    if name != "gok":
        out = np.dstack([out, alpha])
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(DIR / f"{name}-mavi.png")


def main():
    raw = SCENE.read_text(encoding="utf-8")
    scene = json.loads(raw)
    names = {layer["name"] for layer in scene["layers"]}
    layers = []
    for layer in scene["layers"]:
        layers.append(layer)
        name = layer["name"]
        if name not in LAYERS:
            continue
        paint(layer)
        if f"{name}-mavi" in names:
            continue
        cold = copy.deepcopy(layer)
        cold.update(name=f"{name}-mavi", file=f"{name}-mavi.png", tint=0.0)
        cold.setdefault("effects", {})["summit"] = "show"
        if layer.get("blend") == "screen":
            layer.setdefault("effects", {})["summit"] = "hide"
        layers.append(cold)
    for layer in layers:  # everything that changes colour follows the wave; the stars just swap
        if "summit" in layer.get("effects", {}) and layer["name"] not in ("korona", "korona-kizil", "notron"):
            if layer["name"] in ("isin-1", "isin-2"):
                layer["effects"].pop("wave", None)
                layer["effects"]["shrink"] = {"at": STAR, "to": 0.35}
            else:
                layer["effects"]["wave"] = STAR
    scene["layers"] = layers
    SCENE.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("hazir", len(layers))


if __name__ == "__main__":
    main()
