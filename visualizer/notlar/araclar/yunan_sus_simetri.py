"""Yunan cildi ortak süslerini tam simetrik yapar: orta parça tam ortaya kaydırılır,
sol yarı aynalanır. Üst süste her yarı dış ucundan sabit tutularak küçültülür ki
iç uç başlığa (x 427–1243) değmesin.

python visualizer/notlar/araclar/yunan_sus_simetri.py <üst.png> <alt.png> <çıkış klasörü>
"""
import sys
from pathlib import Path

import cv2
import numpy as np

MID = 836
INNER_MAX = 410  # üst süsün sol iç ucu en fazla burada biter


def _shift(img, dx):
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (img.shape[1], img.shape[0]))


def mirrored(img):
    out = img.copy()
    left = img[:, :MID]
    out[:, MID:MID * 2] = left[:, ::-1][:, :img.shape[1] - MID]
    return out


def centre_of(img, x0, x1):
    g = img.max(2).astype(np.float32)
    g[:, :x0] = 0
    g[:, x1:] = 0
    xs = np.nonzero(g > 60)[1]
    return (xs.min() + xs.max()) / 2


def bottom(img):
    c = centre_of(img, 700, 972)  # çelengin iki ucunun ortası
    return mirrored(_shift(img, MID - c))


def top(img):
    left = img.copy()
    left[:, MID:] = 0
    g = left.max(2)
    xs = np.nonzero(g > 60)[1]
    outer, inner = xs.min(), xs.max()
    if inner > INNER_MAX:
        k = (INNER_MAX - outer) / (inner - outer)
        ys = np.nonzero(g > 60)[0]
        cy = (ys.min() + ys.max()) / 2
        m = np.float32([[k, 0, outer * (1 - k)], [0, k, cy * (1 - k)]])
        left = cv2.warpAffine(left, m, (img.shape[1], img.shape[0]), flags=cv2.INTER_AREA)
    return mirrored(left)


if __name__ == "__main__":
    out = Path(sys.argv[3])
    cv2.imwrite(str(out / "ornament-tepe.png"), top(cv2.imread(sys.argv[1])))
    cv2.imwrite(str(out / "ornament-alt.png"), bottom(cv2.imread(sys.argv[2])))
