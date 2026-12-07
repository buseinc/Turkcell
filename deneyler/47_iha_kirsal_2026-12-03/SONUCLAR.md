# Deney 47: Kırsalda İHA, sonuçlar

3 Aralık. Hızlı model, 10 anten çekilişi ortalaması, Al-Hourani banliyö, 38 dBm, 30–120 m.
Dosyalar: `hizli47.json` (deprem gecesi), `hizli47_h04.json`, `hizli47_h15.json`, `hizli47_h21.json` (tipik pazartesi); kayıtlar `*.log`.
ns-3 doğrulaması: aşağıda "ns-3 ile karşılaştırma" (5 Aralık; ek çekilişler 7 Aralık). Kod `run47.py`, `analiz47.py`, sonuç `analiz47.json`.

## Hedef kullanıcılarda servissiz oranı

Hedef kullanıcılar: normal günde kapanan sahadan servis alanlar (normal günde %0). Tablo: kesinti, İHA yok → 1 / 2 / 3 İHA.

**Ana model (bina içi ve araç kaybı açık)**

| Saha | Yük | İHA yok | 1 İHA | 2 İHA | 3 İHA |
|---|---|---|---|---|---|
| 482 | deprem gecesi | %20 | %12 | %8 | %5 |
| 482 | 04:00 | %20 | %9 | %7 | %4 |
| 482 | 15:00 | %19 | %10 | %8 | %6 |
| 482 | 21:00 | %19 | %10 | %8 | %6 |
| 130 | deprem gecesi | %77 | %50 | %41 | %32 |
| 130 | 04:00 | %76 | %56 | %40 | %30 |
| 130 | 15:00 | %89 | %57 | %44 | %31 |
| 130 | 21:00 | %80 | %56 | %45 | %38 |

En iyi yükseklik her durumda 120 m. İHA'lar sahaya 0,8–2,7 km (482) ve 1,7–5,9 km (130) uzakta.

**Kayıpsız hâl (bina içi ve araç kaybı kapalı)**

| Saha | Yük | İHA yok | 1 İHA | 2 İHA | 3 İHA |
|---|---|---|---|---|---|
| 482 | deprem gecesi | %1,2 | %0,1 | (durdu) | |
| 482 | 04:00 / 15:00 / 21:00 | %1,1 / %0,8 / %0,6 | %1,3 / %0,3 / %0,3 | (durdu) | |
| 130 | deprem gecesi | %51 | %10 | %7 | %5 |
| 130 | 04:00 / 15:00 / 21:00 | %54 / %52 / %53 | %14 / %10 / %13 | %7 / %7 / %6 | %5 / %4 / %3 |

"Durdu": 2. İHA iyileştirme getirmedi. Kayıpsız hâlde en iyi yükseklik değişken (30–120 m), farklar çok küçük.

## Okuma

- **Saat neredeyse fark etmiyor.** Kırsalda sorun kalabalık değil, sinyalin ulaşmaması. İHA'nın yükü her saatte düşük kalıyor.
- **482:** 1 İHA kaybın yarısını geri getiriyor; 3 İHA ile kaybın dörtte üçü geri geliyor ama kesinti öncesine tam dönülmüyor.
  Kayıpsız hâlde 482 çökünce zaten neredeyse kimse kopmuyor (komşular karşılıyor); İHA gereksiz.
- **130:** Kayıp büyük; 3 İHA ile bile hedefin %30'u servissiz (ana model). Kayıpsız hâlde 1 İHA yeterince iyi.
  Hedef kullanıcı sayısı çok az (çekiliş başına ~11–15), sonuçlar birkaç kişiye dayanıyor.
- **Yan model (38.901 RMa):** 482 ve 130 ana modelde benzer sonuç veriyor. Kayıpsız 130'da 1 İHA için çok daha kötümser
  (%10 yerine %38–50): orada İHA alçakta (30–70 m) seçildiği için iki model ayrışıyor. 2–3 İHA'da yine yakınlaşıyor.
- Ufak bir kusur: durma kuralı yalnız 2. İHA'dan itibaren bakıyor; 482 kayıpsız 04:00'te 1. İHA durumu çok az kötüleştirdi
  (%1,1 → %1,3). Sonuca etkisi yok (İHA zaten gereksiz).

## ns-3 ile karşılaştırma

5 Aralık. Ana model, tek çekiliş (42), deprem gecesi yükü, 1.473 kullanıcı, 4 s. Gölgelenme ve görüş değişim mesafesi
hızlı modelle aynı (120 m / 60 m). İHA yerleri hızlı modelin seçtiği yerler (120 m). Ayarlar `KURALLAR.md`'de, koşulardan önce yazıldı.
Tek çekiliş olduğu için yüzdeler yukarıdaki 10 çekiliş ortalamasından biraz farklı.

Hedef kullanıcılarda servissiz oranı:

| Saha | Hedef kişi | İHA | ns-3 | Hızlı model | Kişi kişi aynı karar | İHA'ya bağlanan hedef (ns-3 / hızlı) |
|---|---|---|---|---|---|---|
| 482 | 86 | yok | %16 | %19 | %98 | — |
| 482 | 86 | 1 | %10 | %14 | %97 | 39 / 39 |
| 482 | 86 | 3 | %3,5 | %3,5 | %100 | 54 / 54 |
| 130 | 15 | yok | %93 | %93 | %100 | — |
| 130 | 15 | 1 | %47 | %53 | %93 | 13 / 13 |
| 130 | 15 | 3 | %33 | %33 | %100 | 14 / 14 |

- Bütün kullanıcılarda (1.473 kişi) iki model her koşuda kişilerin %98'inden fazlasında aynı kararı veriyor.
- Hedef kullanıcıların ortanca sinyal kalitesi (SINR) yakın: 482 + 3 İHA'da ns-3 11,4 dB, hızlı model 10,8 dB;
  130 + 3 İHA'da −2,8 / −3,2 dB.
- Yani İHA'nın kazancı ns-3'te de aynı: 482'de servissiz %16 → 1 İHA %10 → 3 İHA %3,5; 130'da %93 → %47 → %33.
  Fark olduğunda ns-3 biraz daha iyimser (1 İHA'da 482'de 3 kişi, 130'da 1 kişi); hızlı model temkinli tarafta.
- Her koşu yaklaşık 2,5–2,7 saat sürdü (iki koşu paralel).

### Ek çekilişler: 7 ve 99 (7 Aralık)

Kurallar `KURALLAR.md`'de ("ns-3 ek çekilişler", koşulardan önce yazıldı). Aynı İHA yerleri, İHA yok ve 3 İHA, 8 koşu.
Hedef kullanıcılarda servissiz oranı, ns-3 / hızlı model:

| Saha | İHA | Çekiliş 42 | Çekiliş 7 | Çekiliş 99 | **Ortalama (en az–en çok)** |
|---|---|---|---|---|---|
| 482 | yok | %16 / %19 | %11 / %15 | %17 / %20 | **%15 / %18** (ns-3 %11–17) |
| 482 | 3 | %3,5 / %3,5 | %1,3 / %2,5 | %4,8 / %8,4 | **%3,2 / %4,8** (ns-3 %1–5) |
| 130 | yok | %93 / %93 | %80 / %80 | %50 / %58 | **%74 / %77** (ns-3 %50–93) |
| 130 | 3 | %33 / %33 | %40 / %40 | %25 / %33 | **%33 / %36** (ns-3 %25–40) |

Hedef kişi sayısı: 482'de 86 / 80 / 83, 130'da 15 / 15 / 12.

- Üç çekilişte de İHA'nın kazancı ns-3'te aynı yönde ve aynı büyüklükte: 482'de servissiz ortalama %15 → %3, 130'da %74 → %33.
- Bütün kullanıcılarda kişi kişi aynı karar her koşuda %98,2–99,3. İHA'ya bağlanan hedef kişiler iki modelde her koşuda aynı
  (482: 54, 44, 53; 130: 14, 13, 7).
- Fark olduğunda yine ns-3 biraz daha iyimser (en çok 3 kişi); hızlı model temkinli tarafta.
- 130'da hedef kişi az (12–15), bu yüzden çekilişler arasında oynaklık büyük (İHA'sız %50–93).
