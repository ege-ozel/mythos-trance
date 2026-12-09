"""Athena halesi: iki ayrı, tam daire katman (GPT): Yunan anahtarı halka ve defne çelengi. Dönünce asimetri oluşmasın diye her biri
kendi dairesinin merkezine ((görüntünün sınırlayıcı kutusu) oturtulup 1671x941 tuvalde (834, 461) pivotuna konur.
Çıktı: art/katmanlar/athena/04-hale-halka.png ve 04-hale-celenk.png (siyah zemin, screen). Depo kökünden çalıştır."""
import numpy as np
import cv2
from PIL import Image

W, H = 1671, 941
PIVOT = (834, 461)
RING_R = 340                      # halkanın dış yarıçapı (tuvalde px)
SRC = {'halka': dict(centre=(623.0, 601.5), r_out=527.0, scale_to=RING_R / 527.0),
       'celenk': dict(centre=(626.5, 585.5), r_in=432.0, scale_to=(RING_R * 0.985) / 432.0, y_stretch=1091 / 1061)}  # çelengin iç kenarı halkanın dış kenarına değer


def place(name):
    s = SRC[name]
    src = 'celenk2' if name == 'celenk' else name
    im = np.asarray(Image.open(f'art/kaynak/athena/athena-hale-{src}-gpt.png').convert('RGB'))
    k = s['scale_to']; cx, cy = s['centre']
    # kaynak merkezi -> tuval pivotu, k ile ölçekli
    ky = k * s.get('y_stretch', 1.0)  # çelengin sınırlayıcı kutusu 1091x1061: dikeyde uzatılıp tam daire yapılır
    M = np.float32([[k, 0, PIVOT[0] - k * cx], [0, ky, PIVOT[1] - ky * cy]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderValue=(0, 0, 0))
    Image.fromarray(out).save(f'art/katmanlar/athena/04-hale-{name}.png')


def old_wreath():
    """Kullanıcı eski halenin defne desenini (damarlı büyük yapraklar, ince dal) istedi: GPT yeniden çizince sadeleşti. Bu yüzden eski halenin
    (04-hale.png, yedek 04-hale-eski.png) kendi çelengi kullanılır: halkanın dışındaki kısmı (r > 372; halka dairesi tam, merkez (832, 425.5)
    iç yarıçap 316) alınır, alttaki çiçek (amblem) korunup üst açıklığa 180 derece döndürülmüş kopyası konur, sağ yarı sola aynalanır ve
    yeni halkanın dış yarıçapına (340) uyacak şekilde 0,896 ile ölçeklenir."""
    old = np.asarray(Image.open('art/katmanlar/athena/04-hale-eski.png').convert('RGB')).astype(np.float32)
    h, w = old.shape[:2]
    cx, cy = 832.0, 425.5
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - cx, yy - cy)
    m = np.clip((r - 366) / 12, 0, 1)
    right = old * m[..., None] * (xx >= cx)[..., None]
    mirror = cv2.warpAffine(right, np.float32([[-1, 0, 2 * cx], [0, 1, 0]]), (w, h))
    both = np.maximum(right, mirror)
    # amblem: eski halenin altındaki çiçek (fleur) ayrı bir katman olur (04-hale-amblem.png): altta kendisi, üstteki açıklıkta 180 derece
    # döndürülmüş kopyası; çelenk katmanından silinir (kenarları yumuşak: yaprak ucu kesilmesin)
    zone = (np.clip((105 - np.abs(xx - cx)) / 16, 0, 1) * (yy > 700))[..., None]
    emblem = both * zone
    emblem = np.maximum(emblem, cv2.warpAffine(emblem, cv2.getRotationMatrix2D((cx, cy), 180, 1.0), (w, h)))
    both = both * (1 - zone)
    k = (RING_R * 0.832) / 316.0   # eski halka iç yarıçapı 316 -> yeni halka iç yarıçapı
    M = np.float32([[k, 0, PIVOT[0] - k * cx], [0, k, PIVOT[1] - k * cy]])
    for name, img in (('celenk', both), ('amblem', emblem)):
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0))
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'art/katmanlar/athena/04-hale-{name}.png')


def old_full():
    """Kullanıcı eski halenin bütününü (anahtar halkası + üstünden geçen dal sapları + defne) tam daire ve simetrik istedi. Eski halenin
    halkası zaten tam daire (iç delik 632x633, merkez (832, 425.5), iç yarıçap 316); asimetri yalnız sağ/sol farkı ve altta tek çiçek.
    Sağ yarı sola aynalanır; alttaki çiçek bölgesi üstteki temiz halka şeridinin 180 derece döndürülmüşüyle değiştirilir; çiçek
    (r > 366) iki kopya olarak ayrı amblem katmanına (üst + alt) gider. Çıktı: 04-hale-tam.png ve 04-hale-amblem.png."""
    old = np.asarray(Image.open('art/katmanlar/athena/04-hale-eski.png').convert('RGB')).astype(np.float32)
    h, w = old.shape[:2]
    cx, cy = 832.0, 425.5
    yy, xx = np.mgrid[0:h, 0:w]
    R180 = cv2.getRotationMatrix2D((cx, cy), 180, 1.0)
    right = old * (xx >= cx)[..., None]
    base = np.maximum(right, cv2.warpAffine(right, np.float32([[-1, 0, 2 * cx], [0, 1, 0]]), (w, h)))
    zone = (np.clip((105 - np.abs(xx - cx)) / 16, 0, 1) * (yy > 690))[..., None]
    flip = cv2.warpAffine(base, R180, (w, h))          # üstteki temiz şerit aşağıya
    # Çiçeğin orta tepesi halka şeridinin üstüne biner; yarıçapla kırpmak onu keserdi. Çiçeğin tüm penceresi (halka parçalarıyla)
    # normal karışımla halkanın üstüne konur (aynı eski pikseller, çift parlama olmaz).
    win = (np.clip((100 - np.abs(xx - cx)) / 10, 0, 1) * np.clip((yy - 722) / 6, 0, 1) * np.clip((890 - yy) / 6, 0, 1))[..., None]
    r = np.hypot(xx - cx, yy - cy)
    ax = np.abs(xx - cx)
    rmin = 322 + 28 * np.clip((ax - 58) / 14, 0, 1)      # orta tepe halka üstüne biner, yanlarda yalnız dışa taşan kıvrımlar
    emblem = base * win * np.clip((r - rmin) / 6, 0, 1)[..., None]
    base = base * (1 - zone) + flip * zone
    emblem = np.maximum(emblem, cv2.warpAffine(emblem, R180, (w, h)))
    k = (RING_R * 0.832) / 316.0
    M = np.float32([[k, 0, PIVOT[0] - k * cx], [0, k, PIVOT[1] - k * cy]])
    for name, img in (('tam', base), ('amblem', emblem)):
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0))
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'art/katmanlar/athena/04-hale-{name}.png')


if __name__ == '__main__':
    place('halka'); old_wreath(); old_full()
