# Deney 44: Sındırgı düzeltmesiz, sonuçlar (28 Kasım)

Kurallar `KURALLAR.md`. Kod `hizli44.py` (1. adım), `kesinti44.py` (2. adım), `yan44.py` (yan denemeler); sayılar `hizli44.json`, `kesinti44.json`, `yan44.json`. Kullanıcı dosyası `users44.csv.gz` yalnız yerelde. Gölgeleme / görüş hattı değişme mesafesi 120 m / 60 m (kırsal standart değerleri). İlk hesap yanlışlıkla 50 m / 50 m ile yapılmıştı; sonuçları `eski_50m/` klasöründe, hepsi 1 puan ya da 0,1 dB içinde aynı.

## 1. adım: ölçümle karşılaştırma (hızlı model, 10 çekiliş)

| | Model | Ölçüm (Experia) |
|---|---|---|
| Sinyal gücü, ortanca | −115,9 dBm | −104,7 dBm |
| Sinyal kalitesi, ortanca | 5,9 dB | 11,9 dB |
| Saha başına güç farkı (sınır 5 dB) | 9,9 dB (ortalamada 3,5 dB zayıf) | |
| Saha başına kalite farkı (sınır 3 dB) | 6,4 dB (ortalamada 4,5 dB kötü) | |
| Normal günde servis yok | %25 | |

İki sınır da geçmiyor.

**Saha saha** (güç farkı, model − ölçüm, dB): 440 −21,1; 130 −21,0; 441 −8,0; 482 −1,0; 296 −0,4; 444 +1,3; 443 +7,5; 554 +14,5. 440 ve 130, kullanıcıları kuleden en uzak ve komşusu en uzak (8–9 km) sahalar.

**Kuleye uzaklığa göre** (modeldeki kullanıcılar):

| Uzaklık | 0–0,5 km | 0,5–1 | 1–2 | 2–4 | 4–8 | 8–16 km |
|---|---|---|---|---|---|---|
| Sinyal gücü (ortanca, dBm) | −76 | −86 | −105 | −118 | −131 | −135 |
| Servis yok | %0 | %0 | %2 | %13 | %53 | %66 |

Kullanıcıların %37'si TA'ya göre kuleden 4 km'den uzakta; servissiz kalanların çoğu bunlar.

**Fark nereden geliyor (yan denemeler; ana sonuç görüldükten sonra, yalnız açıklamak için):**

| Hâl | Güç ortancası | Kalite ortancası | Saha başına güç farkı | Saha başına kalite farkı | Servis yok |
|---|---|---|---|---|---|
| Ana model | −115,9 | 5,9 | 9,9 | 6,4 | %25 |
| Bina içi ve araba kaybı yok | −105,6 | 11,8 | 12,5 (7,3 güçlü) | 4,4 | %6 |
| Sürekli yayın %0 | −115,9 | 6,4 | 9,9 | 7,0 | %25 |

- Bütün sahalarda birlikte ~10 dB zayıflık: bina içi ve araba kaybından (kullanıcı başına ortalama ~11 dB). Kayıp kaldırılınca ortancalar ölçümle neredeyse aynı.
- Sahalar arasındaki fark (yakın sahalar güçlü, uzaklar zayıf) kayıpla ilgili değil: kayıp kaldırılınca da 12,5 dB. Modelde sinyal uzaklıkla ölçümdekinden çok daha hızlı düşüyor (deney 21'deki gibi).
- Sürekli yayının etkisi küçük.

Kurala göre model değiştirilmiyor. Kesinti sonuçları bu yüzden iki hâlle veriliyor: ana model (kötümser uç) ve bina içi / araba kaybı olmadan (iyimser uç).

## 2. adım: deprem anında kesinti (hızlı model, 10 çekiliş)

27 Ekim deprem penceresi: 1.473 kullanıcı, ortalama hücre doluluğu 0,23. Ortalama [en düşük–en yüksek]. "Etkilenen" = kesinti yokken kapanan sahaya bağlı olanlar.

| Durum | Hâl | Etkilenen kişi | Servis yok: kesinti yokken → kesintide | Devralan hücrelerin doluluğu |
|---|---|---|---|---|
| K1: 482 | ana model | 88 | %5 → %24 [18–36] | %22 → %27 |
| | kayıpsız | 88 | %0 → %1 [0–3] | %22 → %26 |
| K2: 130 | ana model | 44 | %65 → %92 [88–98] | %26 → %27 |
| | kayıpsız | 44 | %22 → %62 [47–72] | %26 → %29 |
| K3: ikisi | ana model | 132 | %25 → %47 | %25 → %28 |
| | kayıpsız | 132 | %8 → %22 | %25 → %29 |

Bütün bölgede servis yok: ana modelde %25 (kesintiyle %26), kayıpsızda %6 (kesintiyle %7). Hiçbir durumda hücre dolmuyor.

- **482:** Sonuç iki hâl arasında çok değişiyor (+19 ya da +1 puan). 482'nin kullanıcılarına komşuların sinyali tam sınırda ulaşıyor; birkaç dB sonucu belirliyor.
- **130:** İki hâlde de etki büyük (+27 ve +40 puan). Ama 130'un kullanıcılarının çoğu saha açıkken bile modelde servissiz ya da zayıf: saha yalnız, en yakın komşular 9 km ötede ve kullanıcılar uzakta.
- **Kapasite sorunu yok;** sorun sinyalin ulaşması.

## ns-3

N_K0 (kesinti yok) ve N_K1 (482 kapalı): ana model, çekiliş 42, 1.473 kullanıcı, 4 s (doluluk son 3 s'de). Her biri ~2 saat sürdü. Bu iki koşu 50 m / 50 m ile kuruldu; hızlı modelle aynı ayar ve aynı kullanıcılarla karşılaştırıldı (`analiz44.py`, `analiz44.json`).

| | ns-3 | Hızlı model |
|---|---|---|
| Servis yok, bütün kullanıcılar, kesinti yok | %23,6 | %24,8 |
| Servis yok, bütün kullanıcılar, 482 kapalı | %24,7 | %25,9 |
| Servis yok, 482'nin 93 kullanıcısı: kesinti yok → 482 kapalı | %2 → %20 | %3 → %23 |
| Kullanıcı başına "servis var/yok" aynı | %98,8 | |
| Sinyal gücü farkı (ortanca) | 0,00 dB | |
| Hücre doluluğu, ortalama (KPI hedefi 0,23) | 0,18 | 0,23 |
| Dolu hücre | 0 | 0 |

- ns-3 hızlı modeli doğruluyor: 482 çökünce kullanıcılarının yaklaşık beşte biri servis kaybediyor; kişi kişi bakınca iki araç %99 aynı kararı veriyor.
- ns-3'te hücreler hedeften biraz boş (0,18; deney 33'te de 0,17 çıkmıştı). Bu yüzden ns-3'te sinyal kalitesi ortancası 1,7–1,9 dB daha iyi ve servis yok payı 1–3 puan daha düşük.
- 95 kullanıcı ns-3'te hiç bağlanamadı; hızlı modelde de bunlar servis alamayanlar (sinyal çok zayıf).

## Sınırlar

- TA'nın bir biriminin 4,88 m olduğu varsayım; uzaklıklar bu varsayımdan geliyor.
- Experia haziran 2026, KPI 2025.
- Arazi düz kabul ediliyor.
