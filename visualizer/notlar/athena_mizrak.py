"""Athena'nın mızrak ışık katmanı: GPT'nin 4 yakın plan parçası (art/kaynak/athena/athena-mizrak-{A..D}-gpt.png) kapaktaki kutularına
oturtulur. GPT parçaları kapaktaki mızrakla birebir örtüşmediği için her parça kenar haritalarından hesaplanan akışla kapağa doğru
bükülür. Siyah zeminli screen katmanı: art/katmanlar/athena/07c-mizrak.png. Depo kökünden çalıştır."""
import numpy as np
import cv2
from PIL import Image

COVER = 'art/kapaklar/yunan/4.Athena-1672.png'
BOXES = {'A': (430, 10, 650, 230), 'B': (400, 230, 620, 450), 'C': (370, 440, 590, 660), 'D': (340, 600, 560, 820)}
N = 440  # çalışma boyutu (kutu 220 px, 2x)


def grad(im):
    l = cv2.GaussianBlur(im.mean(2), (0, 0), 2.5)
    m = np.hypot(cv2.Sobel(l, cv2.CV_32F, 1, 0), cv2.Sobel(l, cv2.CV_32F, 0, 1))
    return np.clip(m / max(m.max(), 1e-6) * 510, 0, 255).astype(np.uint8)


def tile(name, cover):
    box = BOXES[name]
    c = np.asarray(cover.crop(box).resize((N, N), Image.LANCZOS)).astype(np.float32)
    g = np.asarray(Image.open(f'art/kaynak/athena/athena-mizrak-{name}-gpt.png').convert('RGB').resize((N, N), Image.LANCZOS)).astype(np.float32)
    xs, ys = np.meshgrid(np.arange(N), np.arange(N))
    near = cv2.dilate((g.max(2) > 40).astype(np.uint8), np.ones((61, 61), np.uint8)).astype(np.float32)
    near = cv2.GaussianBlur(near, (0, 0), 15)
    a = grad(c)
    for _ in range(3):
        f = cv2.calcOpticalFlowFarneback(a, grad(g), None, 0.5, 4, 41, 5, 7, 1.5, 0)
        f = cv2.GaussianBlur(f * near[..., None], (0, 0), 8)
        g = cv2.remap(g, (xs + f[..., 0]).astype(np.float32), (ys + f[..., 1]).astype(np.float32), cv2.INTER_CUBIC)
    return np.clip(g, 0, 255), box


def main():
    cover = Image.open(COVER).convert('RGB')
    canvas = np.zeros((941, 1672, 3), np.float32)
    for name in 'ABCD':
        g, (x0, y0, x1, y1) = tile(name, cover)
        g = cv2.resize(g, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        # parçalar birbirine taşan bantlarda en parlak olanı kalsın
        canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], g)
    # GPT parmakların üstüne de şaft çizmiş ve alt ucu kapaktakinden aşağı uzatmış: parmak (ten) piksellerini ve 768. satırın altını sil
    cv = np.asarray(cover)
    hsv = cv2.cvtColor(cv, cv2.COLOR_RGB2HSV).astype(np.float32)
    skin = ((hsv[..., 0] >= 3) & (hsv[..., 0] <= 17) & (hsv[..., 1] > 55)).astype(np.float32)  # OpenCV hue 0-180: ten ~6-16, altın ~20-26
    skin = cv2.GaussianBlur(cv2.dilate(skin, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
    keep = 1 - skin
    yy = np.arange(941, dtype=np.float32)[:, None]
    keep *= np.clip((772 - yy) / 22, 0, 1)
    canvas *= keep[..., None]
    Image.fromarray(canvas.astype(np.uint8)).save('art/katmanlar/athena/07c-mizrak.png')


if __name__ == '__main__':
    main()
