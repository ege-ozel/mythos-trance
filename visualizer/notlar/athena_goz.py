"""Gökyüzündeki iki büyük tüylü göz için ışık katmanı: art/katmanlar/athena/03b-goz.png (siyah zemin, screen).
GPT'nin gözleri kapaktakiyle aynı şekilde çizmediği için yalnız İRİS kısmı (parlayan göz bebeği ve halka) GPT'den alınır;
kirpik ve tüy kenarlarının ışığı kapaktaki mavi tüylerden kodla üretilir. Depo kökünden çalıştır."""
import numpy as np
import cv2
from PIL import Image

SKY = 'art/katmanlar/athena/01-gok.png'
EYES = {'GozSol': ((270, 10, 500, 240), (388, 112)), 'GozSag': ((1165, 10, 1395, 240), (1283, 115))}
IRIS_R = 50      # GPT'den alınacak iris diski (px, 1670x941 tuvali)
FEATHER_SIGMA = 85  # tüy ışığının çan eğrisi genişliği (px)


def bloom(src, weights):
    out = np.zeros_like(src)
    for sig, w in weights:
        out += cv2.GaussianBlur(src, (0, 0), sig) * w
    return out


def main():
    sky = np.asarray(Image.open(SKY).convert('RGB')).astype(np.float32)
    H, W = sky.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    out = np.zeros_like(sky)
    for name, (box, (cx, cy)) in EYES.items():
        x0, y0, x1, y1 = box
        g = np.asarray(Image.open(f'art/kaynak/athena/athena-gok-{name}-gpt.png').convert('RGB').resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)
        full = np.zeros_like(sky); full[y0:y1, x0:x1] = g
        # iris: kapaktaki parlak iris ile GPT irisini kaydırarak hizala (faz korelasyonu)
        win = (slice(cy - 70, cy + 70), slice(cx - 70, cx + 70))
        a = cv2.GaussianBlur(sky[win].mean(2), (0, 0), 2); b = cv2.GaussianBlur(full[win].mean(2), (0, 0), 2)
        (dx, dy), resp = cv2.phaseCorrelate(a, b, cv2.createHanningWindow(a.shape[::-1], cv2.CV_32F))
        if resp < 0.2:  # güvenilmez ölçüm: kaydırma yok
            dx = dy = 0.0
        M = np.float32([[1, 0, -dx], [0, 1, -dy]])
        full = cv2.warpAffine(full, M, (W, H))
        print(name, 'iris shift', round(-dx, 1), round(-dy, 1), 'tepki', round(resp, 2))
        d = np.hypot(xx - cx, yy - cy)
        disc = np.clip((IRIS_R - d) / 24, 0, 1)[..., None] ** 1.5
        iris = full * disc
        # tüy ışığı: kapaktaki mavi tüylerin parlaklığıyla orantılı (eşik yok), irisden uzaklaştıkça yumuşakça sönen geniş bir çan eğrisiyle
        # ağırlıklanır; böylece göz kanatlara pürüzsüz geçer. Baykuş (gri-beyaz) mavi-fark ile elenir.
        r, gg, bb = sky[..., 0], sky[..., 1], sky[..., 2]
        lum = sky.mean(2)
        bright = np.clip((lum - 60) / 110, 0, 1) ** 1.3
        blue = np.clip((bb - r - 6) / 40, 0, 1)
        radial = np.exp(-(d / FEATHER_SIGMA) ** 2)
        feather = bright * blue * radial
        base = sky * feather[..., None] * 1.15
        glow = base + bloom(base, ((4, 0.7), (12, 0.6), (30, 0.4), (60, 0.2)))
        out = np.maximum(out, np.clip(np.maximum(glow, iris), 0, 255))
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save('art/katmanlar/athena/03b-goz.png')


if __name__ == '__main__':
    main()
