"""Kayra Han: a readable emblem between MYTHOS and TRANCE, and a waterfall that reaches the island below.

Run from the repo root: python visualizer/notlar/kayra_amblem_selale.py
"""
import cv2, numpy as np

LAYERS = "art/katmanlar/kayra-han/"

# 1. Emblem: the clear medallion from the bottom of the frame, on a dark disc, in the title gap.
orn = cv2.imread(LAYERS + "10-ornament.png").astype(np.float32)
R = 44
part = orn[889 - R:889 + R, 836 - R:836 + R]
yy, xx = np.mgrid[-R:R, -R:R]
dist = np.hypot(xx + 0.5, yy + 0.5)
bright = np.clip((part.max(2) - 60) / 60, 0, 1)
inside = np.clip(41.5 - dist, 0, 1)                       # the ring and everything in it
spikes = bright * (np.abs(xx) < 8) * np.clip(R - dist, 0, 1)  # top and bottom points only
alpha = np.maximum(inside, spikes)[..., None]
lit = np.clip((part.max(2) - 35) / 70, 0, 1)[..., None]      # where the gold is
gold = 255 * (np.clip(part / 255, 0, 1) ** 0.62) * 1.15       # lifted to the level of the title letters
glow = cv2.GaussianBlur(gold * lit, (0, 0), 2.5) * 0.35
disc = np.maximum(part * (1 - lit) + gold * lit + glow, np.array([6, 9, 14], np.float32)).clip(0, 255)
size = 70
small = cv2.resize(disc, (size, size), interpolation=cv2.INTER_AREA)
mask = cv2.resize(alpha, (size, size), interpolation=cv2.INTER_AREA)[..., None]
out = np.zeros_like(orn)
out[:] = (0, 255, 0)
y, x = 58 - size // 2, 837 - size // 2
out[y:y + size, x:x + size] = small * mask + out[y:y + size, x:x + size] * (1 - mask)
cv2.imwrite(LAYERS + "12-amblem.png", out.clip(0, 255).astype(np.uint8))

# 2. Waterfall: carry the painted fall down along its own line to the next island and end it in spray.
img = cv2.imread("art/kaynak/kayra-han/08-adalar-on-onceki.png").astype(np.float32)
yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
centre = np.interp(yy, [425, 455, 485, 506], [318, 314.5, 311.5, 310])
ramp = np.clip((yy - 425) / 25, 0, 1) * np.clip((508 - yy) / 3, 0, 1)
streak = 0.85 + 0.15 * np.sin(yy * 0.45) * np.sin(yy * 0.17 + 1.0)
core = np.exp(-(((xx - centre) / 2.4) ** 2)) * streak
side = 0.55 * np.exp(-(((xx - centre - 4.0) / 1.2) ** 2)) * (0.8 + 0.2 * np.sin(yy * 0.3))
water = (np.clip(core + side, 0, 1) * ramp * 0.92)[..., None]
img = np.array([236, 228, 232], np.float32) * water + img * (1 - water)
spray = 0.85 * np.exp(-(((xx - 310) / 7.0) ** 2 + ((yy - 505) / 3.5) ** 2))[..., None]
img = np.array([232, 228, 235], np.float32) * spray + img * (1 - spray)
cv2.imwrite(LAYERS + "08-adalar-on.png", img.clip(0, 255).astype(np.uint8))
