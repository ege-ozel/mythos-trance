"""Athena'nın küçük parlama katmanları (siyah zemin, screen): figür (07-parilti) ve gök (03-gok-parilti).
Çalıştır: python visualizer/notlar/athena_parilti.py   (depo kökünden)"""
import numpy as np
import cv2
from PIL import Image

D = 'art/katmanlar/athena/'
BLOOM = ((3, 1.2), (8, 1.4), (18, 1.1), (36, 0.6), (64, 0.3))  # gaussian sigma, weight


def load(name):
    im = np.asarray(Image.open(D + name).convert('RGBA')).astype(np.float32)
    return im[..., :3], im[..., 3] / 255


def disc(shape, x, y, r):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return (xx - x) ** 2 + (yy - y) ** 2 <= r * r


def bright(rgb, gain=1.5, add=40, sat=40):
    hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.minimum(hsv[..., 1] + sat, 255)
    hsv[..., 2] = np.minimum(hsv[..., 2] * gain + add, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)


def bloom(core, mask, weights):
    out = core * mask[..., None]
    m = cv2.dilate(mask.astype(np.float32), np.ones((7, 7)))[..., None]
    for sig, wt in weights:
        out = out + cv2.GaussianBlur(core * m, (0, 0), sig) * wt
    return out


def owl_eyes(rgb, a, points, radius=5):
    mask = np.zeros(rgb.shape[:2], np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    warm = (r > 165) & (g > 95) & (g < 200) & (b < 100) & (r > b + 80) & (a > 0.5)
    for x, y in points:
        mask += (disc(rgb.shape, x, y, radius) & warm).astype(np.float32)
    return np.clip(mask, 0, 1)


def figure():
    rgb, a = load('05-athena.png')
    H, W = a.shape
    core = bright(rgb, 1.1, 15, 70)
    out = np.zeros_like(rgb)
    # owl eyes: helmet, collar, brooch, belt, bracer
    eyes = owl_eyes(rgb, a, [(803, 231), (848, 232), (826, 484), (849, 484), (939, 464), (955, 466),
                             (815, 646), (843, 646), (471, 400)])
    out += bloom(core, eyes, BLOOM)
    # Medusa: icy eyes, a quiet sheen on the snakes
    ice = np.zeros(rgb.shape, np.float32); ice[:] = (170, 215, 255)
    medusa_eyes = np.clip(disc(a.shape, 1273, 753, 3).astype(np.float32) + disc(a.shape, 1305, 755, 3), 0, 1)
    out += bloom(ice, medusa_eyes, ((3, 0.9), (8, 0.8), (18, 0.4), (36, 0.2)))
    # mızrak parıltısı artık GPT katmanından: athena_mizrak.py (07c-mizrak.png)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(D + '07-parilti.png')


def medusa():
    """GPT'nin yakın plan Medusa yılanları (art/kaynak/athena/athena-07b-medusa-yakin-gpt.png) kapaktaki
    (1155, 650, 1405, 900) kutusuna oturtulur: siyah zeminli ışık katmanı."""
    g = np.asarray(Image.open('art/kaynak/athena/athena-07b-medusa-yakin-gpt.png').convert('RGB').resize((250, 250), Image.LANCZOS)).astype(np.float32)
    c = np.asarray(Image.open('art/kapaklar/yunan/4.Athena-1672.png').convert('RGB').crop((1155, 650, 1405, 900))).astype(np.float32)

    def grad(im):
        l = cv2.GaussianBlur(im.mean(2), (0, 0), 2.0)
        m = np.hypot(cv2.Sobel(l, cv2.CV_32F, 1, 0), cv2.Sobel(l, cv2.CV_32F, 0, 1))
        return np.clip(m / m.max() * 510, 0, 255).astype(np.uint8)

    # alt yarıdaki yılanlar kapaktakilerle tam örtüşmüyordu: kenar haritalarından akış hesapla, ışık katmanını oraya doğru büküp
    # 3 px şişir (kapağın gri kenarı görünmesin). Üst yarı (y<100) olduğu gibi kalır.
    xs, ys = np.meshgrid(np.arange(250), np.arange(250))
    wgt = np.clip((np.arange(250)[:, None] - 100) / 30, 0, 1)[..., None] * np.ones((1, 250, 1))
    a = grad(c)
    for _ in range(2):
        f = cv2.calcOpticalFlowFarneback(a, grad(g), None, 0.5, 4, 21, 5, 7, 1.5, 0)
        f = cv2.GaussianBlur(f, (0, 0), 3) * wgt
        g = cv2.remap(g, (xs + f[..., 0]).astype(np.float32), (ys + f[..., 1]).astype(np.float32), cv2.INTER_CUBIC)
    m = np.clip((np.arange(250)[:, None] - 110) / 30, 0, 1)[..., None] * np.ones((1, 250, 1))
    g = g * (1 - m) + cv2.dilate(g, np.ones((3, 3), np.uint8)) * m
    g = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    canvas = Image.new('RGB', (1672, 941), (0, 0, 0))
    canvas.paste(g, (1155, 650))
    # figür katmanının alt şeridi alta_uzat.py ile 913. satırdan 941'e gerildi (780'den itibaren); yılan kuyrukları da aynı gerilmeyle inmeli
    arr = np.asarray(canvas)
    ys = np.arange(941, dtype=np.float32)
    src = np.where(ys < 780, ys, 780 + (ys - 780) * (913 - 780) / (941 - 780)).astype(np.float32)
    canvas = Image.fromarray(cv2.remap(arr, np.repeat(np.arange(1672, dtype=np.float32)[None, :], 941, 0),
                                       np.repeat(src[:, None], 1672, 1), cv2.INTER_LINEAR))
    canvas.save(D + '07b-medusa.png')


def sky():
    """Uçan baykuşların gözleri: GPT'nin yakın plan göz katmanları, gök resminin (1670x941) üstüne
    kapaktaki kutularına oturtulur (A sol, B sağ, C alt sağ). B'de gagadaki küçük turuncu leke silinir."""
    base = Image.open(D + '01-gok.png')
    canvas = Image.new('RGB', base.size, (0, 0, 0))
    for name, box in (('A', (200, 154)), ('B', (1417, 138)), ('C', (1295, 377))):
        g = np.asarray(Image.open(f'art/kaynak/athena/athena-baykus-{name}-goz.png').convert('RGB').resize((140, 140), Image.LANCZOS)).copy()
        if name == 'B':
            g[:, :66] = 0
        canvas.paste(Image.fromarray(g), box)
    canvas.save(D + '03-gok-parilti.png')


def shield():
    """Kalkanın gümüş kenarı, Yunan anahtarı bandı ve defne dalları: figür katmanından gri-beyaz parlak pikseller (ten, mavi kumaş,
    Medusa yılanları hariç) soğuk beyaz-mavi ışıkla parlar. Çıktı: 07d-kalkan.png."""
    rgb, a = load('05-athena.png')
    H, W = a.shape
    yy, xx = np.mgrid[0:H, 0:W]
    hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    silver = (hsv[..., 1] < 45) & (hsv[..., 2] > 165) & (a > 0.5)  # yalnız keskin metal parlamaları
    area = (((xx - 1230) / 195.0) ** 2 + ((yy - 765) / 195.0) ** 2) < 1  # kalkanın dairesi
    area &= ~((xx > 1250) & (yy > 640) & (yy < 900))  # Medusa: kendi katmanı
    hand = cv2.dilate(((hsv[..., 0] >= 3) & (hsv[..., 0] <= 17) & (hsv[..., 1] > 55)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    mask = (silver & area & ~hand).astype(np.float32)
    mask = cv2.GaussianBlur(mask, (0, 0), 0.8)
    core = np.clip(rgb * 1.25 + np.array([10, 25, 45], np.float32), 0, 255)
    out = bloom(core, mask, ((2, 0.8), (6, 0.5), (14, 0.3)))
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(D + '07d-kalkan.png')


if __name__ == '__main__':
    figure(); medusa(); sky(); shield()
