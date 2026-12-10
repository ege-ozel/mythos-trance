"""Alttaki madalyonların soluk görünmesini düzeltir.

Kapaktan kesilen soluk daire kopyası (titles.boxes) süslemenin üstüne biniyordu.
Kopya kaldırılır; süslemenin ALTINA dolu koyu bir disk konur, böylece parlak
süsleme olduğu gibi görünür ve arkasındaki harf içinden geçmez.

Çalıştır: python visualizer/notlar/madalyon_zemini.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

SCENES = Path(__file__).resolve().parents[1] / "scenes"
# tanrı: (disk rengi, diskin altında duracağı katman; None = disk gerekmez)
GODS = {
    "kayra-han": (None, None),  # süsleme zaten dolu (blend normal)
    "ulgen": (None, None),  # kendi dolu madalyon katmanı var
    "umay": ((7, 7, 12), "ornament"),
    "yel-ana": ((3, 7, 16), "ornament"),
    "mergen": ((8, 5, 18), "ornament"),
    "erlik": ((2, 12, 6), "ornament-friz"),
    "tulpar": ((2, 6, 16), "ornament"),
}

for god, (colour, above) in GODS.items():
    path = SCENES / f"{god}.json"
    raw = path.read_bytes()
    scene = json.loads(raw.decode("utf-8"))
    circles = [box for box in scene["titles"]["boxes"] if "circle" in box]
    if not circles:
        continue
    scene["titles"]["boxes"] = [box for box in scene["titles"]["boxes"] if "circle" not in box]
    if above:
        x, y, radius = circles[0]["circle"]
        width, height = scene["canvas"]
        rows, columns = np.mgrid[:height, :width]
        alpha = np.clip((radius - np.hypot(columns - x, rows - y)) / 3.0, 0.0, 1.0) * 255.0
        disc = np.dstack([np.full((height, width, 3), colour, np.float64), alpha])
        folder = (SCENES / scene["layers_dir"]).resolve()
        Image.fromarray(disc.round().astype(np.uint8), "RGBA").save(folder / "madalyon-zemin.png")
        names = [layer["name"] for layer in scene["layers"]]
        scene["layers"].insert(names.index(above), {
            "name": "madalyon-zemin", "file": "madalyon-zemin.png", "key": "black",
            "tint": 0.0, "blend": "normal", "scale": 1.0, "motions": [], "effects": {},
            "origin": [width // 2, height // 2], "target": [width // 2, height // 2],
            "shield": True})
    text = json.dumps(scene, ensure_ascii=False, indent=2) + "\n"
    if b"\r\n" in raw:
        text = text.replace("\n", "\r\n")
    path.write_bytes(text.encode("utf-8"))
    print(god, "ok")
