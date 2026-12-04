"""Kuyaş: hale mandalasını iki halkaya ayırır, ayrı ayrı dönsünler diye.

02-hale-mandala.png'de iç çemberler ile runik kuşak arasında boş bir aralık var (merkezden
~370-378 px). Ayrılınca:
  02-hale-ic.png   iç çemberler, üçgenler ve elmaslar (hep görünür, yavaş döner)
  02-hale-dis.png  runik kuşak ve en dış çizgi (ters yöne döner, güçle belirir)
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/kuyas/'
MERKEZ, SINIR = (834.0, 460.0), 374.0  # mandalanın merkezi; iki halkanın arasındaki boşluk

if __name__ == '__main__':
    hale = cv2.imread(KAT + '02-hale-mandala.png').astype(np.float32)
    y, x = np.mgrid[0:hale.shape[0], 0:hale.shape[1]]
    ic = np.clip((SINIR + 2 - np.hypot(x - MERKEZ[0], y - MERKEZ[1])) / 4, 0, 1)[..., None]
    cv2.imwrite(KAT + '02-hale-ic.png', (hale * ic).astype(np.uint8))
    cv2.imwrite(KAT + '02-hale-dis.png', (hale * (1 - ic)).astype(np.uint8))
