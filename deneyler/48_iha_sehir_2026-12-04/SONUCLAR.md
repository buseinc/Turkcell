# Deney 48: Şehirde büyüyen kesinti ve İHA, sonuçlar (hızlı model)

5 Aralık. Hızlı model, 3 anten çekilişinin ortalaması. Kod `hizli48.py`, sayılar `hizli48.json`, kayıt `hizli48.log`.
ns-3 kullanılmadı (bu bilgisayarda şehir koşusu yapılamıyor, bkz. KURALLAR "Bilinen sınırlar").
Arama ayarları: her İHA için en iyi 10 aday nokta, 4 yükseklik (30/60/90/120 m) denendi. Yeni İHA kazanç getirmeyince durduruldu.

Hedef kullanıcılar: normal bir günde kapanan sahalardan servis alanlar. "Veri": aldıkları veri, normal güne göre.
"Dolu hücre": dolu durumdaki yer hücreleri ve İHA hücreleri birlikte.

## 15:30 (bağlı kişi en çok)

| Kapanan | Hedef kişi | | İHA yok | İHA ile (durduğu sayı) |
|---|---|---|---|---|
| 4 saha | ~520 | servissiz / veri / dolu hücre | %0,8 / %94 / 2 | 5 İHA: %0,4 / %99 / 0 (2 İHA'da zaten %98) |
| 8 saha | ~920 | | %2,5 / %77 / 5 | 3 İHA: %1,4 / %88 / 4 |
| 16 saha | ~1.490 | | %15 / %57 / 10 | 9 İHA: %4 / %80 / 9 |

## 21:15 (veri kullanımı en çok)

| Kapanan | Hedef kişi | | İHA yok | İHA ile (durduğu sayı) |
|---|---|---|---|---|
| 4 saha | ~210 | servissiz / veri / dolu hücre | %2,6 / %98 / 0 | 5 İHA: %1,1 / %99 / 0 |
| 8 saha | ~425 | | %3,9 / %90 / 4 | 4 İHA: %2,1 / %98 / 1 |
| 16 saha | ~900 | | %14 / %60 / 11 | 11 İHA: %4,5 / %90 / 8 |

İHA sayısına göre, 16 sahalık kesinti:
- 15:30: servissiz %15 → %9 (1 İHA) → %6 (3) → %5 (5) → %4 (9). Veri %57 → %60 → %64 → %67 → %80.
- 21:15: servissiz %14 → %10 (1) → %8 (3) → %6 (5) → %4,5 (11). Veri %60 → %63 → %69 → %75 → %90.

Şekiller: `sekil_iha_egri.png` (İHA sayısına göre eğriler), `sekil_iha_harita.png` (çekiliş 42, haritada kullanıcılar).

## Konum ve yükseklik

- İHA'lar çoğunlukla kesinti merkezinin 100–700 m yakınında. 4 sahada 2. İHA'dan sonrakiler 1–2 km uzağa gidiyor; bunların kazancı çok küçük.
- Yükseklik az fark ediyor: aynı adımda 4 yükseklikte servissiz oranı en çok 2 puan, veri çoğunlukla en çok 3 puan değişiyor.
  Seçilen yükseklikler 30 m ile 120 m arasında karışık; belirgin bir "en iyi yükseklik" yok.
- Yan model (yoğun şehir, sinyal daha zor ulaşıyor): ilk İHA daha zayıf (16 saha, 15:30'da servissiz %9 yerine %11).
  İHA'ların hepsi konunca sonuç neredeyse aynı (16 saha, 15:30: %4 / %80; 21:15: %4,6 / %89).

## Okuma

- **4 saha:** şehir bunu kendisi kaldırıyor. 1–2 İHA küçük bir iyileştirme sağlıyor.
- **8 saha:** kapasite sorunu başlıyor (15:30'da veri %77, 5 dolu hücre). 3–4 İHA veriyi %88–98'e çıkarıyor.
- **16 saha:** büyük kayıp. 9–11 İHA servissizi %15'ten %4–5'e indiriyor, ama veri normale dönmüyor (%80–90).
  İHA'ların hepsi dolu: bir İHA en fazla bir hücre kadar kapasite getiriyor, 16 sahanın (48 hücre) yerini tutamıyor.
- **Saat:** 15:30'da kesinti bölgesinde daha çok kişi var (merkez gündüz kalabalık), kayıp daha büyük, İHA'lar daha çabuk doluyor.
  21:15'te aynı sayıda İHA veriyi daha çok geri getiriyor.
- **Kırsalla fark:** kırsalda sorun sinyalin ulaşmamasıydı ve saat fark etmiyordu. Şehirde sorun kapasite ve saat fark ediyor.

## Yan soru: İHA'lar ayrı frekansta olsa

Kod `ayri_frekans48.py`, sayılar `ayri_frekans48.json`. Aynı İHA yerleri kullanıldı; tek fark, İHA'ların ayrı bir 20 MHz frekansta
çalışması. Böylece yer sahalarıyla İHA'lar birbirini bozmuyor. Kullanıcı hangi frekansta sinyali güçlüyse ona bağlanıyor.
Hangi frekans bandının kullanılacağı bir varsayım.

| Durum | İHA | Servissiz: aynı / ayrı frekans | Veri: aynı / ayrı frekans |
|---|---|---|---|
| 15:30, 8 saha | 3 | %1,4 / %1,1 | %88 / %98 |
| 15:30, 16 saha | 9 | %4,1 / %2,6 | %80 / %85 |
| 21:15, 8 saha | 4 | %2,1 / %1,9 | %98 / %99 |
| 21:15, 16 saha | 11 | %4,5 / %2,8 | %90 / %96 |
| 4 saha (iki saat) | 5 | fark yok | fark yok |

- Fark en çok 8 ve 16 sahada çıkıyor: ayrı frekansla servissiz kalanlar yaklaşık üçte bir azalıyor, veri 5–10 puan artıyor.
- Tek İHA'da bile fark var: 15:30, 8 saha, 1 İHA'da veri %79 yerine %92.
- Not: İHA yerleri aynı frekansa göre seçildi. Ayrı frekansa göre seçilseydi fark daha da büyük olabilirdi.
