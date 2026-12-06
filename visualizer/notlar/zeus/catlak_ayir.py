"""GPT'nin çatlakları mavi parlayan Zeus'undan yalnız parlayan damarları ayırır.

GPT figürü bizim 06-zeus.png'ye ECC ile hizalanır; damar = GPT'de bizimkinden belirgin
biçimde daha mavi olan pikseller, yalnız kol ve gövde bölgesinde (gözler hariç). Siyah zeminli katman çıkar.

python visualizer/notlar/zeus/catlak_ayir.py <GPT görseli> <06-zeus.png> <çıkış.png>
"""
import sys

import cv2
import numpy as np

REGION = [(425, 440), (470, 420), (560, 420), (640, 425), (700, 435), (780, 450), (860, 465),
          (910, 500), (895, 565), (840, 600), (790, 625), (720, 640), (650, 625), (610, 590),
          (560, 565), (470, 555), (430, 525)]


def blueness(img):
    f = img.astype(np.float32)
    return f[..., 0] - np.maximum(f[..., 1] * 0.55, f[..., 2])  # B, G, R


def split(gpt, ours):
    g1 = cv2.cvtColor(ours, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(gpt, cv2.COLOR_BGR2GRAY).astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    _, warp = cv2.findTransformECC(g1, g2, warp, cv2.MOTION_AFFINE,
                                   (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5), None, 5)
    aligned = cv2.warpAffine(gpt, warp, (ours.shape[1], ours.shape[0]),
                             flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
    region = np.zeros(ours.shape[:2], np.uint8)
    cv2.fillPoly(region, [np.array(REGION, np.int32)], 1)
    diff = aligned.astype(np.float32) - ours.astype(np.float32)
    # bluer than our figure: blue rises more than red
    vein = np.clip((diff[..., 0] - 0.6 * np.maximum(diff[..., 2], 0) - 18) / 45, 0, 1) * region
    vein = cv2.morphologyEx(vein, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    vein = cv2.morphologyEx(vein, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))  # loose specks
    # a thin core: GPT's own bright vein lines, inside where it turned blue
    grey = cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lines = cv2.morphologyEx(grey, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    where = cv2.dilate((vein > 0.25).astype(np.uint8), np.ones((3, 3), np.uint8))
    vein = np.clip((lines - 10) / 30, 0, 1) * where
    glow = np.clip(cv2.GaussianBlur(vein, (0, 0), 4.5) * 2.2, 0, 1)
    # the colour of his eyes: a pale cyan-white core in a blue glow (BGR)
    core, halo = np.array([252, 252, 211], np.float32), np.array([203, 141, 77], np.float32)
    layer = halo * glow[..., None] * 0.8 + (core - halo * 0.8) * vein[..., None]
    return np.clip(layer, 0, 255).astype(np.uint8), warp


if __name__ == "__main__":
    layer, warp = split(cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2]))
    print("hizalama", np.round(warp, 4).tolist())
    cv2.imwrite(sys.argv[3], layer)
