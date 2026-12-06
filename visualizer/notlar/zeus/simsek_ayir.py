"""Zeus'un şimşeğini arka (simsek) ve ön (simsek-on) katmanlara ayırır.

GPT'nin şimşeği (ana şimşek + kollar) şimşeksiz Zeus'un arkasına girer. Yumruğun
altındaki ana şimşek parçası ise Zeus'un önüne çizilir: kapakta da şimşek yumruktan
çıkıp kolun önünden iner. Ayarlar kullanıcıyla deneme kareleri üzerinden seçildi
(2026-12-05): arka 18 px sola, ön parça ondan 12 px sağa ve 10 px aşağı.

    python visualizer/notlar/zeus/simsek_ayir.py <GPT şimşeği.png> <çıktı klasörü>
"""
import sys
from pathlib import Path

import cv2
import numpy as np

BACK_SHIFT = (-18, 0)
FRONT_SHIFT = (12, 10)  # arka katmana göre
BELOW_FIST = 325  # bu satırın altındaki ana şimşek öne geçer


def _move(image, dx, dy):
    h, w = image.shape[:2]
    return cv2.warpAffine(image, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))


def split(lightning: np.ndarray):
    back = _move(lightning.astype(np.float32), *BACK_SHIFT)
    grey = cv2.cvtColor(back.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    core = cv2.morphologyEx((grey > 150).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(core)
    main = np.zeros_like(core)
    for i in range(1, count):
        if stats[i, cv2.CC_STAT_AREA] > 300:  # ince kollar değil, kalın ana şimşek
            main[labels == i] = 1
    main[:BELOW_FIST] = 0
    weight = cv2.dilate(main, np.ones((25, 25), np.uint8)).astype(np.float32)
    weight = cv2.GaussianBlur(weight, (31, 31), 0)[..., None]
    front = _move(back * weight, *FRONT_SHIFT)
    back = back * (1 - weight)
    return np.clip(back, 0, 255).astype(np.uint8), np.clip(front, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    back, front = split(cv2.imread(str(source)))
    out.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out / "05-simsek.png"), back)
    cv2.imwrite(str(out / "07-simsek-on.png"), front)
    print("ok", back.shape)
