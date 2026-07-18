# Mythos Trance — Web Sitesi Proje ve İçerik Rehberi

Bu doküman, **Mythos Trance** YouTube kanalının izleyici kitlesini test etmek, "Eski Türk Tanrıları" konseptiyle bağ kurmalarını sağlamak ve ürün (merch/duvar kağıdı) ilgisini sıfır maliyetle ölçmek (**Smoke Test**) amacıyla **GitHub Pages** üzerinde kurulacak statik web sitesinin mimarisini, kod bloklarını ve içerik metinlerini içerir.

---

## 🏛️ 1. Site Mimarisi & Dönüşüm Hunisi (Funnel)

GitHub Pages üzerinde tek sayfalık (Landing Page) veya hafif çok sayfalı bir yapı kurulacaktır. Ziyaretçi akışı şu şekilde tasarlanmıştır:

```
[YouTube 1 Saatlik Mix] (Açıklama/Sabit Yorum Linki)
          │
          ▼
[Mythos Trance Web Sitesi] 
     ├── HİKAYE: Müzikteki tanrıların şamanik kökenleri (Aktif Tutma)
     ├── DİJİTAL SANAT: Albüm kapaklarının sergilenmesi (Görsel Bağ)
     └── SMOKE TEST: "Koleksiyon Satın Al" veya "Duvar Kağıdı İndir" Butonları
              │
              ▼
[DÖNÜŞÜM NOKTASI] 
     ├── Tıklama İstatistikleri (GA4 / Clarity Event)
     └── E-posta Toplama Formu (Gelecekteki Gerçek Satış Kitlesi)
```

---

## 🛠️ 2. Teknik Altyapı & Sayaç Kurulumları

GitHub Pages tamamen statik olduğu için backend kodları yerine istemci taraflı (client-side) ücretsiz analitik araçları entegre edilir.

### A. Google Analytics 4 (GA4) Buton Tıklama İzleme
Kullanıcıların "Tişörtü İncele" veya "Satın Al" butonlarına tıklama oranını ölçmek için HTML elementine `onclick` eventi tanımlanır.

```html
<!-- GitHub Pages HTML dosyanızın içine ekleyeceğiniz buton örneği -->
<button class="cta-button" onclick="gtag('event', 'click_merch_test', {
  'event_category': 'SmokeTest',
  'event_label': 'Tengri_Tshirt_Click'
}); openModal();">
  Koleksiyonu İncele
</button>
```

### B. Microsoft Clarity (Ekran Kaydı & Isı Haritası)
Kullanıcıların sayfayı ne kadar aşağı kaydırdığını ve Suno parçalarının isimlerine odaklanıp odaklanmadığını izlemek için aşağıdaki kod `<head>` etiketinin içine eklenir:

```html
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window,document,"clarity","script","YOUR_CLARITY_PROJECT_ID");
</script>
```

---

## 📝 3. Web Sitesi İçerik Metinleri (Copywriting)

### A. Giriş (Hero) Bölümü
*   **Ana Başlık:** Ritimlerin Ötesinde Bir Mitoloji: Mythos Trance
*   **Alt Başlık:** Kulaklığınızda Suno ile hayat bulan kadim frekanslar, ekranınızda şamanik bir evren. 1 saatlik mix'te dinlediğiniz Eski Türk Tanrıları'nın görkemli hikayelerini keşfedin ve mitolojiyi hissedin.

### B. Mitolojik Hikaye Alanı (Örnek İçerik)
> **Tengri — Göklerin Sonsuz Ritim Hâkimi**
> *Mix'teki 1. ve 5. Parçaların İlham Kaynağı*
> 
> Kadim Türk inancında gökyüzünün sonsuz maviliğini ve evrenin mutlak düzenini temsil eden en yüce varlık. Müzikte duyduğunuz o derin, atmosferik sub-bass'lar ve yukarı tırmanan synth melodileri, Tengri’nin gök kubbedeki adımlarını simgeler. Suno'nun ürettiği bazı analog frekanslar, bilerek ham ve mistik bırakılmıştır; çünkü şamanların davulları da kusursuz değil, ruhaniydi.

### C. Smoke Test (Sahte Kapı) Kurgusu ve Metinleri

Sitede t-shirt görsellerinin (mock-up) altında **"Sınırlı Sayıda Koleksiyonu Satın Al"** butonu yer alacaktır. Kullanıcı butona tıkladığında doğrudan kart bilgisi istenmeyecek, aşağıdaki **Dürüst Bilgilendirme Modalı** açılacaktır:

#### 📥 E-posta Toplama & Bilgilendirme Penceresi Metni:
> 🏛️ **Mythos Sığınağına Hoş Geldiniz!**
> 
> *Tengri, Kayra Han ve Umay Ana temalı özel basım tişört ve yüksek çözünürlüklü duvar kağıdı koleksiyonumuza gösterdiğiniz yoğun ilgi için teşekkür ederiz.*
> 
> Bu seri şu an **üretim ve kalite kontrol** (baskı testleri) aşamasındadır. Yapay zeka estetiği ile kadim kültürümüzü birleştiren bu ürünleri ilk siz giymek veya ekranınıza taşımak isterseniz, aşağıya e-posta adresinizi bırakabilirsiniz. 
> 
> **Abonelere Özel:** Koleksiyon çıktığı an e-posta adresinize **%20 indirim kodu** ve ücretsiz dijital duvar kağıdı paketi gönderilecektir.
> 
> `[ E-posta Adresiniz ]` -> `[ Kadim Dünyaya Katıl ]`

---

## 🔮 4. Gelecek Planlaması ve Ölçekleme

1.  **Geri Bildirim Analizi (15-30 Gün):** YouTube'dan gelen her 100 kişiden kaçının bu modalı açtığı incelenir. Dönüşüm oranı %3 ve üzerindeyse kitle bu konsepti sahiplenmiş demektir.
2.  **Shopier ve Altyapı Geçişi:** İlerleyen süreçte statik yapıdan çıkmak gerekirse veya doğrudan satış kararı alınırsa; her ürün için Shopier üzerinde bir link oluşturulup GitHub Pages'taki butonlara `href="https://shopier.com/urun_linki"` şeklinde kolayca gömülebilir.
3.  **Evren Genişlemesi:** Türk mitolojisi serisi tamamlandıktan sonra, HTML yapısı bozulmadan sadece metinler ve görseller değiştirilerek **Yunan (Volume 2)** ve **Mısır (Volume 3)** mitolojilerine ait alt sayfalar hızlıca deploy edilebilir.

---
*Bu rehber Mythos Trance projesinin dijital ve stratejik temelini oluşturmak üzere hazırlanmıştır.*
