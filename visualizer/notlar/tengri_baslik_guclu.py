"""TENGRİ adını kalın ve parlak yapar (2026-12-14). "MYTHOS TRANCE" aynen kalır.

Harfler 3x3 genişletme ile kalınlaşır, gamma ve kazançla parlar. Girdi 12-baslik.png
(dokunulmaz), çıktı 12-baslik-guclu.png.
"""
import cv2
import numpy as np

L = 'art/katmanlar/tengri/'
NAME_TOP = 600  # bu satırın altı tanrı adı

art = cv2.imread(L + '12-baslik.png').astype(np.float32)
name = art[NAME_TOP:]
wide = cv2.dilate(name, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
bold = name + 0.75 * (wide - name)
bold = 255 * np.power(np.clip(bold / 255, 0, 1), 0.85) * 0.94  # tavan: patlayan piksel azalsın
art[NAME_TOP:] = bold
cv2.imwrite(L + '12-baslik-guclu.png', np.clip(art, 0, 255).astype(np.uint8))
print('ok')
