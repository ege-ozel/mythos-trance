"""Albasti: light layer for the outstretched hand, cut from the scene's own figure layer
(the figure has a corrected hand with shorter nails, so the cover's hand would show as a ghost double;
GPT's redrawn hand could not be aligned either). Black ground, soft edge, in canvas (cover) coordinates.
Usage (repo root): python visualizer/notlar/albasti_el_isik.py art/katmanlar/albasti/09-el.png
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from visualizer.assets import load_layer  # noqa: E402

scene = json.loads(Path("visualizer/scenes/albasti.json").read_text(encoding="utf-8"))
fig = next(x for x in scene["layers"] if x["name"] == "albasti")
rgba = load_layer(Path("art/katmanlar/albasti") / fig["file"], fig["key"]).astype(np.float32)
s, (ox, oy), (tx, ty) = fig.get("scale", 1.0), fig["origin"], fig.get("target", fig["origin"])
M = np.array([[s, 0, tx - s * ox], [0, s, ty - s * oy]], np.float32)
W, H = 1672, 941
rgb = cv2.warpAffine(rgba[..., :3] * (rgba[..., 3:] / 255.0), M, (W, H))
box = np.zeros((H, W), np.float32)
box[380:545, 618:812] = 1.0
luma = rgb.mean(2)
lit = np.clip((luma - 45.0) / 60.0, 0, 1)  # lit hand, nails and the energy on it; dark robe and hair stay out
m = lit * cv2.GaussianBlur(box, (0, 0), 6.0)
cv2.imwrite(sys.argv[1], (rgb * m[..., None]).clip(0, 255).astype(np.uint8)[..., ::-1])
print("lit share of hand box:", float((m > 0.2).mean()))
