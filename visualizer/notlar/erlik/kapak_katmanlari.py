"""Erlik, kapağa sadık katmanlar (GPT, 2026-12-03): yeşil zemini kendi maskesiyle siler.
Motorun yeşil anahtarı parlayan yeşil gözleri ve yeşil deriyi de silerdi; burada yalnız
kenara bağlı büyük düz yeşil zemin silinir, içerideki her yeşil kalır. Çıktı: <ad>-k.png (RGBA)."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'

def read(name):
    return cv2.imdecode(np.fromfile(L + name, np.uint8), 1).astype(np.float32)

def write(name, img):
    for attempt in range(3):  # klasördeki dosyalar ara sıra kilitli
        try:
            cv2.imencode('.png', img)[1].tofile(L + name); return
        except OSError:
            if attempt == 2: raise

def matte(f):
    excess = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    screen = (excess > 120).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(screen, 8)
    screen = np.isin(labels, [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 3000])
    # Zincir halkaları arası gibi küçük delikler: rengi zemin yeşiline çok yakınsa o da zemin.
    key = np.median(f[screen], axis=0)
    screen |= np.linalg.norm(f - key, axis=2) < 45
    alpha = 1.0 - cv2.GaussianBlur(cv2.dilate(screen.astype(np.uint8), np.ones((3, 3), np.uint8))
                                   .astype(np.float32), (0, 0), 0.8)
    rim = cv2.dilate(screen.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    out = f.copy()  # kenardaki zemin yeşili sızıntısı alınır
    out[..., 1] = np.where(rim, np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]) * 1.15), f[..., 1])
    return np.dstack([out, alpha * 255]).round().clip(0, 255).astype(np.uint8)

if __name__ == '__main__':
    for n in ('10-taht-sonuk', '11-taht-parlak', '12-ordu', '13-kale'):
        f = cv2.resize(read(n + '.png'), (1672, 941), interpolation=cv2.INTER_CUBIC)  # GPT bazen 1670-1671 verir
        write(n + '-k.png', matte(f))
    print('ok')


def glow():
    """Taht ışığı: parlak taht (11) eksi sönük taht (10). Sönük tahtın maskesi içinde, yeşili
    sönük hâlinden belirgin artan pikseller: kılıç kenarları ve rünleri, gözler, kafatası, sütun rünleri.
    Parlak tahtın kendi maskesi kullanılmaz: parlak kenarlar zemin yeşiline bağlanıp silinirdi."""
    ak = cv2.imdecode(np.fromfile(L + '10-taht-sonuk-k.png', np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32)
    inside = cv2.erode((ak[..., 3] > 128).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    b = cv2.resize(read('11-taht-parlak.png'), (1672, 941), interpolation=cv2.INTER_CUBIC)
    a = ak[..., :3]
    # İki taht neredeyse aynı (SIFT: ölçek 1.0008, kayma -0.4 px); hizalama gereksiz.
    lit = cv2.dilate(a.max(2), np.ones((3, 3), np.uint8))
    g, other = b[..., 1], np.maximum(b[..., 0], b[..., 2])
    part = np.clip((g - lit - 40) / 60, 0, 1) * (g > other + 15) * inside
    part = cv2.morphologyEx(part.astype(np.float32), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    light = b * part[..., None]
    return light

def split(light):
    """Uyanma sırası için ayrı ışıklar: gözler, rünler (taht sütunları), kılıç."""
    h, w = light.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    sword = (x > 470) & (x < 640) & (y > 220) & (y < 880)
    eyes = ((x > 790) & (x < 880) & (y > 190) & (y < 240)) | ((x > 795) & (x < 875) & (y > 470) & (y < 515))
    runes = ~sword & ~eyes
    # Göz ışığındaki tek piksellik siyah delikler (parlak tahttaki beyaz parıltı) kapatılır.
    eye = light * eyes[..., None]
    middle = cv2.medianBlur(eye.clip(0, 255).astype(np.uint8), 3).astype(np.float32)
    hole = (eye.sum(2) < 0.7 * middle.sum(2)) & (middle.sum(2) > 150)
    eye = np.where(hole[..., None], middle, eye)
    # Kılıç kenarındaki beyaz çizginin yanındaki siyah dikiş (sönük tahtın gri kenarı farkı
    # sildiği için): yalnız beyaz çizgiye yakın, uzun dikey koyu şeritler yataydan doldurulur.
    blade = light * sword[..., None]
    shut = cv2.morphologyEx(blade.clip(0, 255).astype(np.float32), cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8))
    seam = ((blade.sum(2) < 0.7 * shut.sum(2)) & (shut.sum(2) > 150)).astype(np.uint8)
    seam = cv2.dilate(cv2.morphologyEx(seam, cv2.MORPH_OPEN, np.ones((7, 1), np.uint8)), np.ones((3, 1), np.uint8))
    white = cv2.morphologyEx((blade.min(2) > 170).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 1), np.uint8))
    seam = (seam & cv2.dilate(white, np.ones((1, 9), np.uint8))) > 0
    blade = np.where(seam[..., None], shut, blade)
    return {'15-isik-kilic.png': blade, '15-isik-goz.png': eye,
            '15-isik-run.png': light * runes[..., None]}

if __name__ == '__main__':
    for name, part in split(glow()).items():
        write(name, part.clip(0, 255).astype(np.uint8))
    print('isik ok')


def lights_of(name):
    """Boyalı katmanın kendi yanan yeşilleri (pencereler, mangallar, ordunun gözleri), siyah zeminde."""
    k = cv2.imdecode(np.fromfile(L + name, np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32)
    f, alpha = k[..., :3], k[..., 3] / 255
    excess = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    part = np.clip((excess - 70) / 80, 0, 1) * np.clip((f[..., 1] - 120) / 80, 0, 1) * alpha
    return (f * part[..., None]).clip(0, 255).astype(np.uint8)

if __name__ == '__main__':
    write('16-kale-isik.png', lights_of('13-kale-k.png'))
    write('16-ordu-isik.png', lights_of('12-ordu-k.png'))
    print('kale/ordu isik ok')
