"""Erlik tahtı: kullanıcının upscale ettiği 04-taht-upscale.png (5x) sahnenin 2 katına indirilir.
Sahnede scale 0.5 ile oturur; dokular 1080p çıktıda daha net kalır.
Kılıcın ortasındaki boyalı (bulanık) rünler silinir: yerine kilic_isik.py keskin rünleri koyar."""
import cv2, numpy as np
L = 'art/katmanlar/erlik/'
K = 2
up = cv2.imdecode(np.fromfile(L + '04-taht-upscale.png', np.uint8), 1)
two = cv2.resize(up, (K * 1672, K * 941), interpolation=cv2.INTER_AREA)
# Bıçağın iç şeridi (kenarların arası), sahne koordinatında.
STRIP = np.int32([(543, 385), (577, 385), (577, 500), (571, 700), (563, 800),
                  (559, 800), (551, 700), (543, 500)]) * K
strip = np.zeros(two.shape[:2], np.uint8); cv2.fillPoly(strip, [STRIP], 1)
f = two.astype(np.float32) / 255
lit = (f[..., 1] - np.maximum(f[..., 0], f[..., 2])) > 0.12
runes = cv2.dilate((lit & (strip > 0)).astype(np.uint8), np.ones((5, 5), np.uint8))
# Silinen yer düz siyah değil, bıçağın kendi metali: yeşil ışık (rün parıltısı) çıkarılır,
# kırmızı-mavi kanallarındaki doku kalır; rünler metalde soluk kazıma izi gibi durur.
steel = (f[..., 0] + f[..., 2]) / 2  # yeşil parıltısız parlaklık
steel = np.minimum(steel, cv2.GaussianBlur(steel, (0, 0), 6) * 1.1)  # eski rün izleri bastırılır
steel = steel * 0.85 + 0.03
fill = np.dstack([steel * 0.95, steel * 1.08, steel * 0.92])  # koyu, hafif yeşile çalan çelik
inside = cv2.GaussianBlur(strip.astype(np.float32), (0, 0), 2.0)[..., None]
two = np.round(255 * np.clip(f * (1 - inside) + fill * inside, 0, 1)).astype(np.uint8)
# Kendi maskesi: yalnız büyük düz yeşil zemin silinir. Motorun yeşil anahtarı Erlik'in
# yeşil derisini de zemin sanıp soluk ve yarı saydam yapıyordu.
f = two.astype(np.float32)
excess = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
screen = (excess > 150).astype(np.uint8)
count, labels, stats, _ = cv2.connectedComponentsWithStats(screen, 8)
screen = np.isin(labels, [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 4000])
alpha = 1.0 - cv2.GaussianBlur(cv2.dilate(screen.astype(np.uint8), np.ones((3, 3), np.uint8))
                               .astype(np.float32), (0, 0), 1.0)
# Kenardaki zemin yeşili sızıntısı alınır; içerideki boyalı yeşil kalır.
rim = cv2.dilate(screen.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
out = f.copy()
out[..., 1] = np.where(rim, np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]) * 1.15), f[..., 1])
out[screen] = f[screen]  # zeminin rengi aynen kalır (kilic_isik.py onu anahtar diye tanır)
rgba = np.dstack([out, alpha * 255]).round().clip(0, 255).astype(np.uint8)
for attempt in range(3):  # klasördeki dosyalar ara sıra kilitli: yeniden dene
    try:
        cv2.imencode('.png', rgba)[1].tofile(L + '04-taht-2x.png'); break
    except OSError:
        if attempt == 2: raise
print('ok', two.shape, int(runes.sum()), float(alpha.mean()))
