# Deney 51: sonuçlar

7 Aralık. Kurallar `KURALLAR.md`. Kod `harita51.py` (harita), `kontrol51.py` (kontrol), sonuç `kontrol51.json`.

## Harita tam hızlı modelle aynı sonucu veriyor mu?

188 yerleşim (21:15; 4, 8, 16 saha kapalı; 1–11 İHA; rastgele ve Deney 48'in yerleri), 3 çekiliş ortalaması.
Ayrıca 15:30, 16 saha, 16 yerleşim.

| Ölçü | Sınır | 4 saha | 8 saha | 16 saha | 15:30, 16 saha | Hepsi (21:15) |
|---|---|---|---|---|---|---|
| Hedefin aldığı veri, ortalama fark (puan) | ≤ 2 | 0,01 | 0,30 | 0,35 | 0,14 | **0,22** |
| Aynı, en büyük fark (puan) | ≤ 5 | 0,19 | 1,55 | 1,39 | 0,30 | **1,55** |
| Hedefte servissiz, ortalama fark (puan) | ≤ 1 | 0,03 | 0,10 | 0,10 | 0,06 | **0,08** |
| Sıralama uyumu, aynı aşama ve İHA sayısı (ortanca) | ≥ 0,90 | 1,00* | 0,95 | 0,98 | 0,96 | **0,98** |
| Sıralama uyumu, bütün yerleşimler | ≥ 0,95 | 0,96 | 0,97 | 0,99 | 0,99 | **0,99** |
| Hız, bir yerleşim ve çekiliş (s) | ≤ 0,05 | 0,038 | 0,016 | 0,016 | 0,020 | **0,023** |

\* 4 sahada yerleşimler arası fark çoğu grupta 1 puanın altında; sıralama yalnız bir grupta hesaplanabildi (kurallardaki ek).

**Sonuç: bütün kabul sınırları tutuyor.** Önceden belirlenen düzeltmeye gerek kalmadı.

**Okuma:**
- Harita, tam modelden ortalama 0,2 puan, en çok 1,6 puan farklı. Tam model bir yerleşimi ~8,5 s'de, harita ~0,02 s'de
  hesaplıyor (~400 kat hızlı).
- Harita hafif kötümser (ortalama −0,15 puan): kullanıcılar İHA'ya geçince yer sahalarının boşalmasını saymıyor.
  Fark İHA sayısı arttıkça büyüyor (16 saha, 11 İHA: ~1,2 puan).
- Aynı İHA sayısındaki yerleşimleri sıralarken en zayıf gruplar 8 sahada 3 ve 11 İHA (0,73 ve 0,78): bu gruplarda
  yerleşimler birbirine çok yakın sonuç veriyor (fark birkaç puan), küçük sapmalar sırayı değiştiriyor.
- Saat değişince (15:30) harita aynı doğrulukta.

**Kullanım:** harita İHA'ların zaman içinde planlanması için hızlı hesap olarak kullanılabilir. Son seçilen planlar yine tam
hızlı modelle (ve mümkünse ns-3 ile) değerlendirilmeli.
