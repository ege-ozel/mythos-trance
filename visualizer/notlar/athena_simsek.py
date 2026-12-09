"""Athena gökyüzündeki yıldırımlar için ışık katmanı: art/katmanlar/athena/03c-simsek.png (siyah zemin, screen).
GPT yıldırımları kapaktakinden farklı yeniden çizdiği (hizalanmadığı) için kodla ayrıldı: gök resminden ince, parlak, mavi-beyaz
çizgiler (top-hat) seçilir, baykuşlar (gri-beyaz) ve gözler dışarıda bırakılır, mavi-beyaz ışıkla parlatılır. Depo kökünden çalıştır."""
import numpy as np
import cv2
from PIL import Image

SKY = 'art/katmanlar/athena/01-gok.png'


def main():
    sky = np.asarray(Image.open(SKY).convert('RGB')).astype(np.float32)
    H, W = sky.shape[:2]
    r, g, b = sky[..., 0], sky[..., 1], sky[..., 2]
    lum = sky.mean(2)
    tophat = lum - cv2.morphologyEx(lum, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    bolt = ((tophat > 16) & (lum > 80) & (b - r > 10)).astype(np.uint8)
    bolt = cv2.morphologyEx(bolt, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    # küçük lekeleri at
    n, lab, st, _ = cv2.connectedComponentsWithStats(bolt, 8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 30])
    # baykuşlar: gri-beyaz, düşük doygunluklu geniş alanlar; gözler: kendi katmanı
    owl = ((b - r < 14) & (lum > 150)).astype(np.uint8)
    owl = cv2.dilate(cv2.morphologyEx(owl, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((15, 15), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(owl, 8)
    owl = np.isin(lab2, [i for i in range(1, n2) if st2[i, cv2.CC_STAT_AREA] >= 900])
    m = (keep & ~owl).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    for cx, cy in ((388, 112), (1283, 115)):  # büyük gözler
        m *= (np.hypot(xx - cx, yy - cy) > 125)
    m[:250, :520] = 0  # tüylü gözler ve kanatları (göz katmanı: athena_goz.py)
    m[:250, 1200:] = 0
    m[915:] = 0
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    core = sky * m[..., None]
    core = np.clip(core * 1.3 + m[..., None] * np.array([40, 60, 70], np.float32), 0, 255)
    out = core.copy()
    for sig, w in ((2, 1.0), (6, 0.9), (16, 0.6), (40, 0.3)):
        out += cv2.GaussianBlur(core, (0, 0), sig) * w
    out = np.clip(out, 0, 255)
    Image.fromarray(out.astype(np.uint8)).save('art/katmanlar/athena/03c-simsek.png')
    # çatırtı: aynı ışık üç bölgeye ayrılır (sol / orta / sağ, 80 px yumuşak geçişli); sahnede her biri kendi aralığında çakar
    x = np.arange(W, dtype=np.float32)
    calm = np.ones((H, W), np.float32)  # büyük gözlerin arkasında çatırtı olmasın: gözlerin çevresi çakma katmanlarında sönük kalır
    for cx, cy in ((388, 112), (1283, 115)):
        calm *= np.clip((np.hypot(xx - cx, yy - cy) - 150) / 90, 0, 1)
    ramp = lambda c: np.clip((x - c) / 80 + 0.5, 0, 1)
    for name, w in (('a', 1 - ramp(560)), ('b', ramp(560) * (1 - ramp(1110))), ('c', ramp(1110))):
        Image.fromarray((out * w[None, :, None] * calm[..., None]).astype(np.uint8)).save(f'art/katmanlar/athena/03d-simsek-{name}.png')
    Image.fromarray((m * 255).astype(np.uint8)).save('C:/Users/4D/AppData/Local/Temp/claude/s/790358834977/scratchpad/simsek_mask.png')


if __name__ == '__main__':
    main()
