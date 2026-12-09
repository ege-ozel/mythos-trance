"""Poseidon: yuksek sesteki isik katmanlarinin gain egrilerini f ile kisar (opaklik degil parlaklik).
Kullanim: python visualizer/notlar/poseidon_kis.py 0.7   (hep art/yedek/poseidon-20261209/poseidon-oncesi-kisma.json'dan baslar)"""
import json, sys
f = float(sys.argv[1])
d = json.load(open("art/yedek/poseidon-20261209/poseidon-oncesi-kisma.json", encoding="utf-8"))
SKIP = {"baslik", "ornament-tepe", "ornament-alt", "goz"}
for l in d["layers"]:
    if l["name"] in SKIP or l.get("blend") != "screen":
        continue
    g = l.get("effects", {}).get("loudness", {}).get("gain")
    if not g:
        continue
    l["effects"]["loudness"]["gain"] = [[x, round(y * (1 - (1 - f) * min(max((x - 0.4) / 0.4, 0), 1)), 3)] for x, y in g]
open("visualizer/scenes/poseidon.json", "w", encoding="utf-8").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
