"""Poseidon: sol deniz atının kaya tabanlarını tahtın kayasına karıştırır (05b-mercan.png, yedek art/yedek/poseidon-20261209).

Kullanım: python visualizer/notlar/poseidon_mercan_karisim.py
Yalnız sol grupta (izleyici soluna göre): deniz atının arkasındaki kaya parçası ve alttaki mercanın taban kayası.
Kayanın kenarı yumuşak sönüyor, turkuaz çerçeve ve macenta saçak koyu kayaya çekiliyor; resim bükülmüyor.
"""
import cv2
import numpy as np

F = "art/katmanlar/poseidon/05b-mercan.png"
YEDEK = "art/yedek/poseidon-20261209/05b-mercan.png"
im = cv2.imread(YEDEK, cv2.IMREAD_UNCHANGED)  # hep yedekten başlar
h, w = im.shape[:2]
a = im[..., 3].astype(np.float32) / 255
bgr = im[..., :3].astype(np.float32)

# bölgeler (kapak koordinatı x0, y0, x1, y1): deniz atının kaya parçası, alt mercanın tabanı
REG = {"at-kaya": (395, 735, 450, 805), "alt-taban": (300, 838, 395, 878)}
reg = np.zeros((h, w), np.float32)
for x0, y0, x1, y1 in REG.values():
    cv2.rectangle(reg, (x0, y0), (x1, y1), 1.0, -1)
reg = cv2.GaussianBlur(reg, (0, 0), 4)

# yalnız kaya pikselleri: koyu/turkuaz/macenta, turuncu mercan ve altın at değil
hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV)
mercan = ((hsv[..., 0] <= 14) | (hsv[..., 0] >= 165)) & (hsv[..., 1] > 110) & (hsv[..., 2] > 110)
altin = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 30) & (hsv[..., 1] > 90) & (hsv[..., 2] > 70)
kaya = ((~mercan) & (~altin) & (a > 0.1)).astype(np.float32)
kaya = cv2.GaussianBlur(kaya, (0, 0), 1.5) * reg

# kenara uzaklığa göre yumuşak sönüm
dist = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
sonum = np.clip(dist / 14.0, 0, 1) ** 1.2
# alt tabanda ayrıca aşağıya doğru sön
yy = np.arange(h, dtype=np.float32)[:, None]
y0, y1 = REG["alt-taban"][1], REG["alt-taban"][3]
asagi = np.clip(1 - (yy - (y0 + 8)) / (y1 - y0 - 8), 0, 1)
a_yeni = a * (1 - kaya) + a * sonum * np.where(yy > y0, asagi, 1) * kaya

# turkuaz çerçeve ve macenta saçağı koyu kayaya çek
b, g, r = bgr[..., 0], bgr[..., 1], bgr[..., 2]
turkuaz = (b > r + 25) & (g > r + 15)
macenta = (r > g + 40) & (b > g + 40)
dev = (turkuaz | macenta).astype(np.float32) * kaya
dev = cv2.GaussianBlur(dev, (0, 0), 1.0)
koyu = np.array([48, 52, 56], np.float32)  # BGR, tahtın kayası
bgr = bgr * (1 - dev[..., None]) + koyu * dev[..., None]

# deniz atına temas gölgesi: at kayanın üstüne oturur (altın piksellerden maske, sağa-aşağı kayık, yumuşak)
at_alan = np.zeros((h, w), np.float32)
cv2.rectangle(at_alan, (330, 640), (450, 800), 1.0, -1)
at = (altin & (a > 0.5)).astype(np.float32) * at_alan
at = cv2.dilate(at, np.ones((5, 5), np.uint8))
M = np.float32([[1, 0, 7], [0, 1, 9]])
golge = cv2.warpAffine(at, M, (w, h))
golge = cv2.GaussianBlur(golge, (0, 0), 7) * 1.0
golge = np.clip(golge - cv2.GaussianBlur(at, (0, 0), 1.5), 0, 1)  # atın kendi üstünde değil
koyu_g = np.array([14, 16, 20], np.float32)
bgr = bgr * (1 - 0.7 * golge[..., None] * a_yeni[..., None])  # kayanın kendi rengini de karart
a_top = a_yeni + golge * (1 - a_yeni)
bgr = (bgr * a_yeni[..., None] + koyu_g * (golge * (1 - a_yeni))[..., None]) / np.maximum(a_top, 1e-3)[..., None]
a_yeni = a_top

out = np.dstack([bgr.clip(0, 255), (a_yeni * 255).clip(0, 255)]).astype(np.uint8)
cv2.imwrite(F, out)
print("tamam")
