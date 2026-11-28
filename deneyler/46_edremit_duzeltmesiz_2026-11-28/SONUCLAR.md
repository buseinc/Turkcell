# Deney 46: Edremit düzeltmesiz, sonuçlar (28 Kasım)

Kurallar `KURALLAR.md`. Kod `hizli46.py`; sayılar `olcum46.json`, `kesinti46.json`. Yalnız hızlı model, 10 anten çekilişi; ns-3 koşusu yapılmadı.

Şehir/kırsal kuralıyla 48 sahanın 27'si şehir, 21'i kırsal; ana 8 sahanın 7'si şehir.

## 1. Ölçümle karşılaştırma

| | Model | Ölçüm (Experia) |
|---|---|---|
| Sinyal gücü, ortanca | −107,1 dBm | −97,9 dBm |
| Sinyal kalitesi, ortanca | 10,0 dB | 14,3 dB |
| Saha başına güç farkı (sınır 5 dB) | 11,0 dB (ortalamada 4,4 dB zayıf) | |
| Saha başına kalite farkı (sınır 3 dB) | 4,0 dB (ortalamada 3,7 dB kötü) | |
| Normal günde servis yok | %11 | |

Saha saha güç farkı (model − ölçüm, dB): 370 +23,4; 005 +0,7; 016 −4,1; 006 −5,4; 529 −11,2; 007 −11,9; 507 −12,2; 105 −14,4.

- İki sınır da geçmiyor. Sındırgı'daki gibi model ölçümden zayıf; 8 sahanın 6'sında model zayıf, en merkezdeki 370'te ise 23 dB güçlü.
- Kullanıcıların %36'sı için, ölçümdeki uzaklıkta kendi sahasının en iyi olduğu bir yön bulunamıyor (şehirde %33–37). Gerçek hücreler modeldekinden daha uzağa hizmet veriyor.

## 2. Deprem anında kesinti

27 Ekim deprem penceresi: iç 24 sahada 655 kullanıcı (hücre başına KPI kullanıcısı × 3), dış sahaların hücrelerinde yük kullanıcıları; ortalama hücre doluluğu 0,18. 10 çekiliş; ortalama [en düşük–en yüksek]. "Etkilenen" = kesinti yokken kapanan sahaya bağlı olanlar.

| Durum | Hâl | Etkilenen kişi | Servis yok: önce → kesintide | Devralan hücrelerin doluluğu |
|---|---|---|---|---|
| E1: 529 | ana model | 55 | %15 → %26 [16–35] | %20 → %27 |
| | kayıpsız | 55 | %1 → %4 [0–9] | %20 → %27 |
| E2: 105 | ana model | 28 | %23 → %44 [22–65] | %18 → %26 |
| | kayıpsız | 28 | %4 → %5 [0–9] | %18 → %27 |

Bütün bölgede servis yok: ana modelde %13, kayıpsızda %2 (kesintiyle 1 puan artıyor). Hiçbir hücre dolmuyor.

- Kayıpsız hâlde kesinti etkisi küçük (+1–3 puan): sık sahalı kıyıda komşular boşluğu dolduruyor. Ana modelde etki +11 ve +21 puan.
- İki hâl arasındaki fark büyük; yine standarttaki bina içi kaybı sonucu belirliyor.
- Yük ayarında bir çekilişte bir hücrenin doluluğu hedeften 0,18 uzak (ana model); ortalama hedefte.

## Sınırlar

- TA birimi 4,88 m varsayımı; kullanıcı uzaklıkları buna bağlı.
- Yük kullanıcıları (dış sahalarda) anten yönüne konuyor; denize düşebilir. Yalnız yük taşıyorlar.
- Experia haziran 2026, KPI 2025. Arazi düz.
