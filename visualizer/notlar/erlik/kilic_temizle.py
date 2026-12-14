"""Erlik kılıcının iki kenar ışığını pürüzsüz yeniden çizer (2026-12-14).

15-isik-kilic.png "yanan kapak eksi sönük taht" farkından geliyor; tahtın gri bıçak kenarı
farkı sildiği için beyaz çizgide siyah noktalar ve kopukluklar kalıyordu. Her kenarın merkez
çizgisi ölçülür, yumuşatılır ve kenarın kendi ortanca kesiti o çizgi boyunca yeniden çizilir.
Ortadaki rünler yalnız küçük deliklerinden temizlenir. Kaynak: art/kaynak/erlik/ (ilk hali).
"""
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

LAYER = Path('art/katmanlar/erlik/15-isik-kilic.png')
BACKUP = Path('art/kaynak/erlik/15-isik-kilic-noktali.png')
TOP, END = 383, 880          # bıçak ışığının ilk ve son satırı
OUT, IN = 13, 8              # kesitin kenardan dışa ve rünlere doğru genişliği
# kenarın kabaca yeri (y, x): tepedeki kıvrım, gövde, sivri uç
EDGES = {-1: [(383, 527), (392, 530), (402, 536), (415, 538), (440, 538), (780, 548), (878, 563)],
         1: [(383, 598), (392, 596), (402, 591), (415, 589), (440, 589), (780, 582), (878, 567)]}


def centre(light, guess):
    """Satır başına kenarın merkezi: tahminin yakınındaki en parlak yerin ağırlığı."""
    rows = np.arange(TOP, END)
    ys, xs = zip(*guess)
    near = np.interp(rows, ys, xs)
    found = []
    for y, x in zip(rows, near):
        cols = np.arange(int(x) - 5, int(x) + 6)
        weight = (light[y, cols].sum(1) / 765.0) ** 6 + 1e-9
        found.append((cols * weight).sum() / weight.sum())
    off = median_filter(np.array(found) - near, 15, mode='nearest')
    return rows, near + gaussian_filter1d(off, 6, mode='nearest')


def sample(light, rows, line, offsets):
    xs = (line[:, None] + offsets[None, :]).astype(np.float32)
    ys = np.repeat(rows[:, None], len(offsets), 1).astype(np.float32)
    return cv2.remap(light, xs, ys, cv2.INTER_LINEAR)


def main():
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        BACKUP.write_bytes(LAYER.read_bytes())
    light = cv2.imread(str(BACKUP)).astype(np.float32)

    out = light.copy()
    y, x = np.mgrid[0:light.shape[0], 0:light.shape[1]]
    # rünler: tek tük siyah delikler ortanca ile kapanır
    median = cv2.medianBlur(light.astype(np.uint8), 3).astype(np.float32)
    hole = (light.sum(2) < 0.6 * median.sum(2)) & (median.sum(2) > 120)
    out[hole] = median[hole]

    lines = {side: centre(light, guess) for side, guess in EDGES.items()}
    drawn = np.zeros_like(light)
    for side, (rows, line) in lines.items():
        offsets = np.arange(-OUT, OUT + 1, dtype=np.float32)
        cut = sample(light, rows, line, offsets)
        body = (rows > 430) & (rows < 770)
        profile = np.percentile(cut[body], 60, axis=0)          # delikler ortancanın altında kalır
        profile = gaussian_filter1d(profile, 0.5, axis=0)
        inward = -side * offsets                                # + yön: rünlere doğru
        profile *= np.clip((IN + 2 - inward) / 4.0, 0, 1)[:, None]
        profile *= np.clip((OUT - np.abs(offsets)) / 4.0, 0, 1)[:, None]
        # bıçak boyunca yumuşak parlaklık değişimi korunur
        level = cut.max(axis=(1, 2))
        level = gaussian_filter1d(median_filter(level, 9, mode='nearest'), 14, mode='nearest')
        level = np.clip(level / profile.max(), 0.75, 1.0) * np.clip((rows - TOP) / 9.0, 0, 1)

        for row, cx, gain in zip(rows, line, level):
            cols = np.arange(int(cx) - OUT, int(cx) + OUT + 2)
            d = cols - cx
            paint = np.stack([np.interp(d, offsets, profile[:, c], left=0, right=0)
                              for c in range(3)], 1) * gain
            drawn[row, cols] = np.maximum(drawn[row, cols], paint)
            keep = np.clip(IN + 2 + side * d, 0, 1) > 0         # rün sütununa dokunma
            out[row, cols[keep]] = 0

    # bıçağın dışındaki kopuk benekler silinir
    outside = np.zeros(light.shape[:2], bool)
    for side, (rows, line) in lines.items():
        for row, cx in zip(rows, line):
            if side < 0:
                outside[row, 522:max(int(cx) - OUT, 522)] = True
            else:
                outside[row, int(cx) + OUT:612] = True
    out[outside] = 0
    out[(y < TOP) & (y > 230) & ((x < 540) | (x > 590)) & (x > 480) & (x < 620)] = 0
    out = np.maximum(out, drawn)
    cv2.imwrite(str(LAYER), np.clip(out, 0, 255).astype(np.uint8))
    print('ok')


if __name__ == '__main__':
    main()
