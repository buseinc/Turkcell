# Deney 44: Sındırgı düzeltmesiz, kurallar (28 Kasım)

Kullanıcıyla 28 Kasım'da kararlaştırıldı. Sonuçlar görülmeden yazıldı.

## Amaç

Sındırgı'yı mesafe düzeltmesi olmadan, şehir modelindeki (deney 40) yöntemle yeniden kurmak. Önce ölçümle karşılaştırmak, sonra deprem anındaki kesintileri (482, 130) yeniden koşmak. Hiçbir sayı ölçüme göre ayarlanmıyor.

## Bölge

Deney 33'teki 24 saha: 8 ana saha (440, 441, 130, 296, 443, 554, 482, 444) ve 16 komşu. Şehir/kırsal kuralı (en yakın 3 sahaya ortalama uzaklık ≤ 931 m ise şehir) uygulandı: **24 sahanın hepsi kırsal** (en yakın 3 sahaya ortalama 1,9–9,4 km).

## Ayarlar: her biri bu bölge için yeniden düşünüldü

| Ayar | Öneri | Kaynak | Eski Sındırgı (deney 33) |
|---|---|---|---|
| Yayılım | RMa, görüş hattı olasılığı RMa formülünden, konuma bağlı | TR 38.901 | RMa |
| Gölgeleme | görüş hattında 4 dB, engelde 8 dB, konuma bağlı; gölgeleme 120 m, görüş hattı 60 m mesafede değişiyor | TR 38.901 Tablo 7.4.1-1, 7.5-6, 7.6.3.1-2 (kırsal değerleri; ilk hesapta yanlışlıkla şehir modelinin 50 m'si kullanılmıştı, 28 Kasım'da kullanıcıyla düzeltildi. ns-3 koşuları N_K0/N_K1 50 m ile kuruldu; hızlı modelle karşılaştırmaları aynı ayarla yapılıyor) | 8 dB, her bağlantıya ayrı |
| Kullanıcının kaybı | %50 bina içi (düşük kayıplı bina, iç mesafe min(U(0,10), U(0,10)) m, dalgalanma 4,4 dB), %50 arabada N(9, 5) dB | TR 38.901 Tablo 7.2-3, 7.4.3 | yoktu |
| Mesafe düzeltmesi | yok | hocanın kararı | vardı |
| Kule yüksekliği | **35 m** | TR 38.901 kırsal senaryo (Tablo 7.2-3, V17.0.0 metninden kontrol edildi; aynı tabloda %50 içeride, %50 arabada). Şehirde 25 m UMa'nın varsayımıydı; burada bütün sahalar kırsal | 30 m |
| Anten | 36.814 deseni, 65°, 15 dBi, 6° eğim, yönler 10 çekiliş | TR 36.814; eğim bilinmiyor | aynı (tek çekiliş) |
| Güç, gürültü | 49 dBm, 9 dB | TR 36.814 | aynı |
| Verici kusuru | %8 | TS 36.104 | aynı |
| Boş hücrenin sürekli yayını | %4,8 (8/168) | TS 36.211 | yoktu |
| Frekans | 1800 MHz bandı, 20 MHz, tek katman | CellMapper | aynı |

## 1. adım: ölçümle karşılaştırma (hızlı model)

- Saat ayrımı yok (deney 21 ve 26 gibi). Yük: her sahanın 3 hücresinde, o sahanın gerçek hücrelerinin KPI'daki ortalama doluluğu (bütün günler; deney 14'ün süzmesi). KPI'sı olmayan sahaya bölgenin ortalaması. Eski deneylerde bütün bölgeye tek değer (0,233) verilmişti; saha başına değer şehir modeliyle aynı yöntem. Ölçüm: Experia'da her hücrenin bütün kayıtları.
  - Neden: kırsalda hücreler boş, asıl konu sinyalin ulaşması; saat sinyal gücünü değiştirmiyor. Sonuç deney 21 ve 26 ile doğrudan karşılaştırılabiliyor.
- Ölçüm noktaları: Experia verisi olan her ana sahaya 100 nokta; uzaklık o sahanın bütün TA kayıtlarından (1 birim 4,88 m), yön kendi sahasının en iyi olduğu yön (12 deneme).
- Karşılaştırma deney 40'taki gibi: Experia'da hücrenin bütün kayıtlarının ortancası, modelde hücrenin noktalarının ortancası; saha ortalaması; 10 çekilişin ortalaması. Sınır: kalite 3 dB, güç 5 dB. Eğitim/test ayrımı yok, çünkü hiçbir şey ayarlanmıyor.
- Geçmezse de bu model kullanılır; fark ve kuleye uzaklığa göre dağılımı yazılır. Deney 21 ile yan yana gösterilir.

## 2. adım: deprem anında kesinti

- Yük: 27 Ekim depremi penceresi (22:48–01:15) KPI'sı.
  - Kişi sayısı: her sahaya, hücre başına bağlı kullanıcı × 3 (deney 33'teki gibi; KPI'sı olmayan 549'a kullanıcı yok).
  - Yer: TA uzaklığı (komşu sahalarda 8 ana sahanın kayıtları birlikte, deney 32 kuralı), yön kendi sahasının en iyi olduğu yön.
  - Trafik: 512 baytlık paketler; her hücrenin paket aralığı, kesinti yokken hücre doluluğu sahanın o penceredeki KPI PRB'sine eşit olacak şekilde (deney 43 yöntemi).
- İki hâl (kullanıcıyla 28 Kasım'da kararlaştırıldı, 1. adımın sonucu görüldükten sonra): **ana model** ve **bina içi / araba kaybı yok**. 1. adımda ana model ölçümden ~10 dB zayıf, kayıpsız hâl ortalamada ölçümle aynı çıktı; ikisi kötümser ve iyimser uç olarak yan yana veriliyor.
- Durumlar:
  - K0: kesinti yok.
  - K1: 482 bütün saha. Gerçekte 4 saat boyunca iki hücresi de defalarca çöktü, sonra biri 19 saat elle kilitlendi (deney 41). Model en kötü durumu alıyor.
  - K2: 130 bütün saha. Gerçekte çökme değil, depremden 1,6 saat sonra yarım saatlik elle kapatma (deney 41). "Kısa kapatma" diye anlatılır.
  - K3: ikisi birden.
- Ölçütler deney 32/43'teki gibi: servis yok SINR < −6,7 dB, zayıf RSRP < −121,8 dBm, dolu hücre PRB ≥ 0,95; etkilenen kullanıcılar ve devralan hücreler.

## Araçlar ve sıra

1. Hızlı model: 1. ve 2. adım, 10 çekiliş.
2. ns-3 (kullanıcıyla 28 Kasım'da kararlaştırıldı): yalnız ana model, çekiliş 42, K0 ve K1. 4 s, ilk 1 s ısınma (doluluk son 3 s'de sayılıyor). Girdiler `hazirla44.py` (kesinti44.py'nin aynı kullanıcıları; yeniden üretim kontrol edildi), koşu `run44.py`. ns-3 sonucu aynı kullanıcılarda hızlı modelle karşılaştırılıyor: kesinti yokken hücre doluluğu, etkilenen 482 kullanıcılarında servis yok payı (önce/sonra). Tutarsa öbür durumlar hızlı modelden veriliyor.
3. Sonra ayrı deneyler: yollardaki araçlar (deney 34) ve Edremit (deney 37) aynı yöntemle.
