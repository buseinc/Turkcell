# Deney 46: Edremit düzeltmesiz, kurallar (28 Kasım)

Kullanıcıyla 28 Kasım'da kararlaştırıldı. Sonuçlar görülmeden yazıldı.

## Amaç

Deney 37'yi (Edremit kıyısında saha kesintisi) mesafe düzeltmesi ve ölçüme ayarlanmış %3 katsayısı olmadan, şehir modeli (deney 40) ve Sındırgı (deney 44) ile aynı yöntemle yeniden yapmak.

## Değişmeyenler (deney 37'den)

- Bölge: 48 saha (8 ana, 40 komşu). Deniz kıyısı OpenStreetMap'ten; kullanıcılar karaya konuyor.
- Kesintiler: E0 yok; E1 529 (gerçekte 28 Ekim'de 45 dakika kesinti yaşamış tek ana saha); E2 105 (deprem anında en kalabalık ana sahalardan biri).
- Yük: 27 Ekim deprem penceresinin KPI'sı (Sındırgı ile aynı deprem).
- Ölçütler deney 44'teki gibi.

## Değişenler

| Ayar | Deney 37 | Öneri | Neden |
|---|---|---|---|
| Mesafe düzeltmesi | vardı | yok | hocanın kararı |
| Sürekli yayın | %3 (ölçüme ayarlı) | %4,8 | LTE yapısı (8/168) |
| Yayılım | bütün bölge kırsal (ölçüme daha iyi uyduğu için seçilmişti) | **saha başına şehir/kırsal kuralı** (931 m): 27 şehir, 21 kırsal saha; ana 8 sahanın 7'si şehir | şehir modeliyle aynı kural |
| Bina içi / araba | yoktu | şehirde %80 bina içi; kırsalda %50 bina içi, %50 araba | TR 38.901 |
| Kule | 30 m | **25 m** | bölge şehir modeli gibi karışık; şehir modelinde 25 m |
| Gölgeleme | 8 dB | şehirde 7, kırsalda 4/8 dB; değişme mesafesi 50 m (şehir modeliyle aynı; ana sahaların 7/8'i şehir) | TR 38.901 |
| Anten yönleri | tek çekiliş | 10 çekiliş | diğer bölgelerle aynı |
| Yan hâl | — | bina içi / araba kaybı yok | deney 44'teki iki hâl gibi |

## Sıra

1. Ölçümle karşılaştırma (hızlı model): Sındırgı gibi saat ayrımı yok; her sahada KPI günlük ortalama doluluk, Experia'nın bütün kayıtları. Ana 8 sahaya 100 nokta, TA uzaklığı, kendi sahasının en iyi olduğu yön.
2. Kesinti (hızlı model): E0–E2, 10 çekiliş, iki hâl. Kullanıcı sayısı: deprem penceresinde hücre başına KPI kullanıcısı × 3; trafik hücre başına KPI doluluğuna ayarlı (deney 43/44 yöntemi).
3. ns-3: sonuç görüldükten sonra kararlaştırılacak (gerekirse E0 ve E1).
