"""Erlik: soldaki yıldırımı gökteki kafatasının arkasına alır.

Kafatasının şekli kendi ışık katmanından (01-gok-aura-kafa) çıkarılır: bulanıklaştır, eşikle,
en büyük parçanın dış zarfını doldur, kenarı yumuşat. Yıldırım bu maskenin içinde silinir;
kafatasına değmeyen öteki yıldırımlar aynen kalır.

Girdi  art/katmanlar/erlik/14-simsek.png, 01-gok-aura-kafa.png (ikisi de gok ile aynı piksel uzayı)
Çıktı  art/katmanlar/erlik/14-simsek-kafa-arkasi.png (kafatası dışında kalan yıldırım)
       art/katmanlar/erlik/14-simsek-kafa-ici.png (yalnız kafatasının içindeki kısım; sahnede
       kafatası söndükçe görünür)
       art/katmanlar/erlik/01-gok-kafasiz.png (RGBA: kafatası boyanmadan önceki gibi gök; yalnız
       kafatası maskesinde görünür, kafatası tamamen söndüğünde gökteki kafatasını örter)
"""
import cv2
import numpy as np

KAT = 'art/katmanlar/erlik/'
ESIK, BULANIK, KENAR = 0.18, 20, 10


def kafa_maskesi(aura: np.ndarray) -> np.ndarray:
    parlak = cv2.GaussianBlur(cv2.cvtColor(aura, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), BULANIK)
    ikili = (parlak > ESIK * parlak.max()).astype(np.uint8)
    _, etiket, durum, _ = cv2.connectedComponentsWithStats(ikili)
    kafa = (etiket == 1 + np.argmax(durum[1:, 4])).astype(np.uint8)
    kontur, _ = cv2.findContours(kafa, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dolu = np.zeros_like(kafa)
    cv2.fillPoly(dolu, [cv2.convexHull(kontur[0])], 1)
    return cv2.GaussianBlur(dolu.astype(np.float32), (0, 0), KENAR)


def kafasiz_gok(gok: np.ndarray, maske: np.ndarray) -> np.ndarray:
    """Kafatasının yeri çevresinden doldurulur; yıldız ve bulut dokusu 300 px sağdaki gökten."""
    dolu = cv2.inpaint(gok, ((maske > 0.05) * 255).astype(np.uint8), 15, cv2.INPAINT_TELEA)
    gf = gok.astype(np.float32)
    doku = np.roll(gf - cv2.GaussianBlur(gf, (0, 0), 6), -300, axis=1)
    renk = np.clip(dolu.astype(np.float32) + doku, 0, 255)
    return np.dstack([renk, maske * 255]).astype(np.uint8)


if __name__ == '__main__':
    simsek = cv2.imread(KAT + '14-simsek.png').astype(np.float32)
    maske = kafa_maskesi(cv2.imread(KAT + '01-gok-aura-kafa.png'))
    cv2.imwrite(KAT + '14-simsek-kafa-arkasi.png', (simsek * (1 - maske[..., None])).astype(np.uint8))
    cv2.imwrite(KAT + '14-simsek-kafa-ici.png', (simsek * maske[..., None]).astype(np.uint8))
    cv2.imwrite(KAT + '01-gok-kafasiz.png', kafasiz_gok(cv2.imread(KAT + '01-gok-koyu.png'), maske))
