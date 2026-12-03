"""Erlik göğü: yeşil bulutsu ayrı ışık katmanlarına (sol: kafatası, sağ: gezegen tarafı).
Taban gök %30'a kısılır; bulutsu `add` ile üstüne eklenince toplam kapaktaki göğe eşit olur.
Böylece bulutsu güç eğrisiyle uyanırken damar damar çizilerek açılır (Tengri nebulası gibi)."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
TABAN = 0.3
sky = cv2.imdecode(np.fromfile(L + '01-gok-gezegensiz.png', np.uint8), 1).astype(np.float32)
base = sky * TABAN
aura = sky - base
h, w = sky.shape[:2]
x = np.arange(w)[None, :, None]
# Ortada 120 px yumuşak geçiş: iki yarı toplanınca tam bulutsu.
left = np.clip((w / 2 + 60 - x) / 120, 0, 1)
# Buluttaki kafatası kendi katmanı: yumuşak elips maske, sol bulutsudan çıkarılır.
y = np.arange(h)[:, None, None]
skull = np.clip(1.4 - np.hypot((x - 350) / 150, (y - 215) / 185), 0, 1)
skull = cv2.GaussianBlur(skull[..., 0], (0, 0), 25)[..., None] * left
for name, img in (('01-gok-koyu.png', base), ('01-gok-aura-sol.png', aura * left * (1 - skull)),
                  ('01-gok-aura-kafa.png', aura * skull), ('01-gok-aura-sag.png', aura * (1 - left))):
    cv2.imencode('.png', np.round(np.broadcast_to(img, sky.shape)).astype(np.uint8))[1].tofile(L + name)
print('ok')
