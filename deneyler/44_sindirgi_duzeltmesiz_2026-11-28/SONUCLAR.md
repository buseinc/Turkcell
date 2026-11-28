# Deney 44: Sındırgı düzeltmesiz, sonuçlar (28 Kasım)

Kurallar `KURALLAR.md`. Kod `hizli44.py`; sayılar `hizli44.json`, yan denemeler `yan44.json`. Kullanıcı dosyası `users44.csv.gz` yalnız yerelde. Şimdilik hızlı model (1. ve 2. adım, 10 çekiliş); ns-3 koşuları yapılmadı.

## Ana model ölçümle

| | Model | Ölçüm (Experia) |
|---|---|---|
| Sinyal gücü, ortanca | −115,7 dBm | −104,7 dBm |
| Sinyal kalitesi, ortanca | 6,0 dB | 11,9 dB |
| Saha başına güç farkı (sınır 5 dB) | 10,0 dB (ortalamada 3,8 dB zayıf) | |
| Saha başına kalite farkı (sınır 3 dB) | 6,5 dB (ortalamada 4,7 dB kötü) | |
| Normal günde servis yok | %26 | |

İki sınır da geçmiyor.

## Saha saha (güç farkı, model − ölçüm, 10 çekilişin ortalaması)

| 440 | 130 | 441 | 482 | 296 | 444 | 443 | 554 |
|---|---|---|---|---|---|---|---|
| −21,3 | −21,9 | −8,2 | −0,7 | +0,1 | +0,8 | +6,0 | +14,5 |

440 ve 130, kullanıcıları kuleden en uzak olan ve komşusu en uzak (8–9 km) sahalar.

## Kuleye uzaklığa göre (modeldeki kullanıcılar)

| Uzaklık | 0–0,5 km | 0,5–1 | 1–2 | 2–4 | 4–8 | 8–16 km |
|---|---|---|---|---|---|---|
| Sinyal gücü (ortanca, dBm) | −75 | −86 | −105 | −118 | −131 | −136 |
| Servis yok | %0 | %0 | %3 | %14 | %53 | %69 |

Kullanıcıların %37'si TA'ya göre kuleden 4 km'den uzakta. Servissiz kalanların çoğu bunlar.

## Fark nereden geliyor: yan denemeler

Ana sonuç görüldükten sonra, yalnız açıklamak için yapıldı; ana modelin yerine geçmez.

| Hâl | Güç ortancası | Kalite ortancası | Saha başına güç farkı | Saha başına kalite farkı | Servis yok |
|---|---|---|---|---|---|
| Ana model | −115,7 | 6,0 | 10,0 | 6,5 | %26 |
| Bina içi ve araba kaybı yok | −105,2 | 11,7 | 12,5 (7,2 güçlü) | 4,6 | %7 |
| Sürekli yayın %0 | −115,7 | 6,5 | 10,0 | 7,2 | %26 |

- **Bütün sahalar birlikte ~10 dB zayıf:** Bina içi ve araba kaybından geliyor (kullanıcı başına ortalama ~11 dB). Kayıp kaldırılınca ortancalar ölçümle neredeyse aynı.
- **Sahalar arasındaki fark (yakın sahalar güçlü, uzaklar zayıf):** Kayıpla ilgisi yok; kayıp kaldırılınca bile saha başına fark 12,5 dB. Sebebi deney 21'deki gibi: modelde sinyal uzaklıkla ölçümdekinden çok daha hızlı düşüyor.
- Sürekli yayının etkisi küçük.

## Ne anlama geliyor

- Düzeltmesiz standart model Sındırgı'da ölçüme uymuyor. Sorun bu bölgede uzak kullanıcılar: TA'ya göre çoğu 4 km'den uzakta ve modelde onlara sinyal yetmiyor.
- Bu modelle kesinti sonucu kötümser olur: normal günde bile %26 servissiz.
- Kurala göre model değiştirilmiyor; bu fark açıkça yazılıyor. Kesinti sonuçları bu yüzden iki hâlle veriliyor (aşağıda).

## 2. adım: deprem anında kesinti (hızlı model)

Kod `kesinti44.py`, sayılar `kesinti44.json`. 27 Ekim deprem penceresi: 1.473 kullanıcı, ortalama hücre doluluğu 0,23. 10 çekiliş; ortalama [en düşük–en yüksek]. "Etkilenen" = kesinti yokken kapanan sahaya bağlı olanlar.

| Durum | Hâl | Etkilenen kişi | Servis yok: kesinti yokken → kesintide | Devralan hücrelerin doluluğu |
|---|---|---|---|---|
| K1: 482 | ana model | 89 | %5 → %24 [18–33] | %22 → %27 |
| | kayıpsız | 89 | %1 → %2 [0–5] | %22 → %26 |
| K2: 130 | ana model | 45 | %70 → %95 [91–100] | %25 → %26 |
| | kayıpsız | 45 | %25 → %65 [54–71] | %24 → %28 |
| K3: ikisi | ana model | 134 | %27 → %48 | %24 → %27 |
| | kayıpsız | 134 | %9 → %23 | %24 → %28 |

Bütün bölgede servis yok: ana modelde %25 (kesintiyle %26), kayıpsızda %6 (kesintiyle %7). Hiçbir durumda hücre dolmuyor.

- **482:** Sonuç iki hâl arasında çok değişiyor: kesinti, servissiz kalanları ana modelde 19 puan, kayıpsızda 1 puan artırıyor. Yani 482'nin kullanıcılarının komşulardan servis alıp alamayacağı tam sınırda; birkaç dB'lik kayıp sonucu belirliyor.
- **130:** İki hâlde de kesinti büyük etki yapıyor (+25 ve +40 puan). Ama 130'un kullanıcılarının çoğu saha açıkken bile servissiz ya da zayıf: 130 yalnız ve kullanıcıları uzakta (TA'ya göre), en yakın komşular 9 km ötede. Modelde 130'un kendi kapsaması da zayıf.
- **Kapasite sorunu yok;** sorun yine sinyalin ulaşması.

## Sınırlar

- TA'nın bir biriminin 4,88 m olduğu varsayım; birim kesin bilinmiyor. Uzaklıklar bu varsayımdan geliyor.
- Experia haziran 2026, KPI 2025.
- Arazi düz kabul ediliyor.
