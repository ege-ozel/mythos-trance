"""Ay Ata'nın ayı 3B küre olarak döner.

Üç dosya üretir:
- 08-hilal-duz.png: hilalin içindeki boyalı kraterler silinir (kenar ışığı kalır),
  karanlık tarafa soluk bir "dünya ışığı" küresi eklenir.
- 01-gok-aysiz.png: gökyüzü resminin içindeki sabit ay silinir.
- 08-ay-harita.png: kürenin tamamını saran yüzey haritası (krater + ışık damarı).
  Sahnede planets {"surface": ..., "flat": true} ile hilalin üstüne çarpılır.

Çalıştır: python visualizer/notlar/ay_ata_ay.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, gaussian_filter, map_coordinates

FOLDER = Path(__file__).resolve().parents[2] / "art" / "katmanlar" / "ay-ata"
EARTHSHINE = np.array([26.0, 44.0, 80.0])  # karanlık tarafın rengi

art = np.asarray(Image.open(FOLDER / "08-hilal.png").convert("RGB")).astype(np.float64)
height, width = art.shape[:2]
light = art.max(axis=2)

# Dış daire (hilalin dış kenarına en küçük karelerle oturtuldu).
centre, radius = (823.0, 443.0), 354.0

inside = binary_erosion(binary_fill_holes(light > 45), iterations=7)
tone = np.dstack([gaussian_filter(art[..., c] * inside, 45) for c in range(3)])
tone /= np.maximum(gaussian_filter(inside.astype(float), 45), 1e-3)[..., None]
soften = gaussian_filter(inside.astype(float), 3)[..., None]
flat = art * (1.0 - soften) + tone * soften

y, x = np.mgrid[:height, :width]
r = np.hypot(x - centre[0], y - centre[1]) / radius
disc = np.clip((1.0 - r) * radius / 3.0, 0.0, 1.0)
limb = 0.55 + 0.45 * np.clip(r, 0.0, 1.0) ** 3
shine = EARTHSHINE * (disc * limb)[..., None]
flat = 255.0 - (255.0 - flat) * (255.0 - shine) / 255.0
Image.fromarray(flat.clip(0, 255).astype(np.uint8)).save(FOLDER / "08-hilal-duz.png")

# Gökyüzü resmindeki ikinci (sabit) ay silinir: yumuşak zemin çevreden, yıldızlar
# resmin sağ yanından alınır.
sky = np.asarray(Image.open(FOLDER / "01-gok.png").convert("RGB")).astype(np.float64)
sy, sx = np.mgrid[:sky.shape[0], :sky.shape[1]]
far = np.hypot(sx - 838.0, sy - 356.0)
hole = np.clip((318.0 - far) / 40.0, 0.0, 1.0)[..., None]
around = (far > 318.0).astype(float)
smooth = np.dstack([gaussian_filter(sky[..., c] * around, 130) for c in range(3)])
smooth /= np.maximum(gaussian_filter(around, 130), 1e-4)[..., None]
fine = sky - np.dstack([gaussian_filter(sky[..., c], 12) for c in range(3)])
fill = smooth + np.roll(fine, -575, axis=1)
clean = sky * (1.0 - hole) + fill * hole
Image.fromarray(clean.clip(0, 255).astype(np.uint8)).save(FOLDER / "01-gok-aysiz.png")

# Yüzey haritası: küre üstünde üretilir, böylece dikiş ve kutup sıkışması olmaz.
W, H = 1536, 768
lon = (np.arange(W) + 0.5) / W * 2 * np.pi - np.pi
lat = (np.arange(H) + 0.5) / H * np.pi - np.pi / 2
lon, lat = np.meshgrid(lon, lat)
point = np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)])
rng = np.random.default_rng(7)
lattice = rng.random((64, 64, 64))


def noise(scale, shift):
    return map_coordinates(lattice, (point * scale + shift).reshape(3, -1), order=3,
                           mode="grid-wrap").reshape(H, W)


warp = np.stack([noise(3.0, s) - 0.5 for s in (5.0, 17.0, 29.0)])
point = point + 0.18 * warp
seas = noise(2.2, 3.0) * 0.65 + noise(5.0, 11.0) * 0.35
surface = np.clip((seas - 0.5) * 4.5 + 0.5, 0.0, 1.0)
surface = 0.10 + 0.60 * surface + 0.36 * (noise(14.0, 23.0) - 0.5) + 0.26 * (noise(33.0, 41.0) - 0.5)
for scale, strength, sharp in ((6.0, 0.75, 16), (13.0, 0.55, 14), (24.0, 0.3, 12)):
    vein = (1.0 - np.abs(2.0 * noise(scale, 31.0 + scale) - 1.0)) ** sharp
    surface += strength * vein * np.clip(noise(3.0, 47.0) * 2.0 - 0.5, 0.0, 1.0)

for count, low, high in ((7, 0.10, 0.18), (45, 0.04, 0.08), (260, 0.012, 0.032)):
    for _ in range(count):
        middle = rng.normal(size=3)
        middle /= np.linalg.norm(middle)
        size = rng.uniform(low, high)
        far = np.arccos(np.clip(np.tensordot(middle, point / np.linalg.norm(point, axis=0), 1), -1, 1)) / size
        surface *= 1.0 - 0.22 * np.clip((0.85 - far) / 0.25, 0.0, 1.0)
        surface += 0.18 * np.exp(-((far - 1.0) / 0.16) ** 2)

surface = np.clip(surface, 0.0, 1.15)
dark, mid, pale = np.array([40, 62, 105]), np.array([125, 160, 215]), np.array([240, 248, 255])
low = np.clip(surface * 2.0, 0.0, 1.0)[..., None]
up = np.clip(surface * 2.0 - 1.0, 0.0, 1.0)[..., None]
colour = (dark + (mid - dark) * low) * (1.0 - up) + pale * up
Image.fromarray(colour.clip(0, 255).astype(np.uint8)).save(FOLDER / "08-ay-harita.png")
