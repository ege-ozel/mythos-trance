"""Cut a light layer out of a scene layer's own pixels (so it lines up exactly and follows the figure).

Usage (repo root):
  python visualizer/notlar/figur_isik.py <scene> <layer> <out.png> --box x0,y0,x1,y1 [--box ...]
         [--low 60 --span 60] [--blue] [--feather 6] [--preview prev.png]
Boxes are in canvas (cover) coordinates, as the layer is placed in the scene at rest. Inside the boxes, pixels
brighter than --low fade in over --span (luma 0..255); --blue/--red/--gold use that colour's excess instead of luma.
The layer is saved black-ground RGB in canvas coordinates (use origin = target = [836,470], scale 1, blend screen).
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from visualizer.assets import load_layer  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("scene"); ap.add_argument("layer"); ap.add_argument("out")
ap.add_argument("--box", action="append", required=True)
ap.add_argument("--low", type=float, default=60.0); ap.add_argument("--span", type=float, default=60.0)
ap.add_argument("--mode", choices=["luma", "blue", "red", "gold"], default="luma")
ap.add_argument("--feather", type=float, default=6.0)
ap.add_argument("--inset", type=int, default=0, help="drop the outer N px of the layer silhouette (rim light)")
ap.add_argument("--preview")
a = ap.parse_args()

sp = Path(a.scene)
d = json.loads(sp.read_text(encoding="utf-8"))
l = next(x for x in d["layers"] if x["name"] == a.layer)
folder = (sp.parent / d["layers_dir"]).resolve()
rgba = load_layer(folder / l["file"], l["key"]).astype(np.float32)
s = l.get("scale", 1.0)
ox, oy = l.get("origin", (rgba.shape[1] / 2, rgba.shape[0] / 2)); tx, ty = l.get("target", (ox, oy))
M = np.array([[s, 0, tx - s * ox], [0, s, ty - s * oy]], np.float32)
W, H = d["canvas"]
rgb = cv2.warpAffine(rgba[..., :3] * (rgba[..., 3:] / 255.0), M, (W, H))
alpha = cv2.warpAffine(rgba[..., 3] / 255.0, M, (W, H))
box = np.zeros((H, W), np.float32)
for b in a.box:
    x0, y0, x1, y1 = (int(v) for v in b.split(","))
    box[y0:y1, x0:x1] = 1.0
r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
if a.mode == "luma":
    v = rgb.mean(2)
elif a.mode == "blue":
    v = bl - 0.5 * (r + g) * 0.6
elif a.mode == "red":
    v = r - 0.5 * (g + bl)
else:
    v = r - bl
lit = np.clip((v - a.low) / a.span, 0, 1)
m = lit * cv2.GaussianBlur(box, (0, 0), a.feather)
if a.inset:
    inner = cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((2 * a.inset + 1,) * 2, np.uint8))
    m *= cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 3.0)
out = (rgb * m[..., None]).clip(0, 255).astype(np.uint8)
cv2.imwrite(a.out, out[..., ::-1])
print(f"{a.out}: lit share of canvas {float((m > 0.2).mean()):.3%}")
if a.preview:
    cv2.imwrite(a.preview, np.hstack([rgb.clip(0, 255).astype(np.uint8)[..., ::-1], out[..., ::-1]]))
