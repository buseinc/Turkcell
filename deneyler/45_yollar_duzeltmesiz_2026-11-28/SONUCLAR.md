# Deney 45: Yollarda hareket, düzeltmesiz, sonuçlar (28 Kasım)

Kurallar `KURALLAR.md`. Kod `hizli45.py` (1. adım), `hazirla45.py` ve `run45.py` (ns-3); sayılar `hizli45.json`, `plan45.json`.

## 1. adım: yol boyunca kapsama (hızlı model, 10 çekiliş)

Ana sahaların 6 km çevresindeki 301 km ana yol, 50 m'de bir nokta; rotalar 10 m'de bir. Ağ ve yük deney 44'ün deprem anı hesabıyla aynı. Ana hâlde her yol noktası bir arabanın içinde (ortalama 9 dB kayıp); kayıpsız hâlde araba kaybı yok. Servis yok = sinyal kalitesi < −6,7 dB. Ortalama [en düşük–en yüksek].

**Servissiz yol (km):**

| | Hâl | Kesinti yok | 482 kapalı | 130 kapalı | İkisi kapalı |
|---|---|---|---|---|---|
| Bütün yollar (301 km) | ana model | 59 [56–64] | 62 | 76 [70–81] | 78 |
| | kayıpsız | 9 [8–11] | 9 | 20 [17–23] | 20 |
| Rota A: il yolu, 130'un yanı (16,7 km) | ana model | 3,8 | — | 10,3 [9,4–11,8] | — |
| | kayıpsız | 0,6 | — | 4,1 [3,2–5,7] | — |
| Rota B: D240, 482'nin yanı (10,9 km) | ana model | 0,7 | 1,2 | — | — |
| | kayıpsız | 0,0 | 0,1 | — | — |

En uzun tek kopukluk, rota A, 130 kapalı: ana modelde 0,8 km, kayıpsızda 0,5 km.

Yol türüne göre (ana model, kesinti yok → 130 kapalı): devlet yolu (bölünmüş) 2,9 → 3,3 km; devlet yolu 3,0 → 3,0; il yolu 9,9 → 16,4; köy/bağlantı yolu 43 → 53 km.

- **130 kapanınca il yolu (rota A) en çok etkilenen yer:** servissiz kısım ana modelde 3,8'den 10,3 km'ye, kayıpsızda 0,6'dan 4,1 km'ye çıkıyor. Kesintinin eklediği 3,5–6,5 km.
- **482 kapanınca D240 neredeyse etkilenmiyor** (+0,1–0,5 km); çevresi sahalarla dolu.
- **Ana modelde kesinti yokken bile yolların %20'si servissiz;** çoğu köy ve bağlantı yolları, kuleye uzak yerler. Kayıpsız hâlde %3. Deney 44'teki gibi modelin uzak yerleri zayıf göstermesinin payı büyük.
- Devlet yolları her durumda büyük ölçüde sağlam.
- Eski düzeltmeli hesapla (deney 34) karşılaştırma: kesinti yokken 3,4 km, 130 kapalı 18,1 km; rota A'da 130 kapanınca 6,8 km.

## 2. adım: ns-3, hareketli araçlar

Hazırlık (`hazirla45.py`): dört koşu (rota A kesintisiz / 130 kapalı, rota B kesintisiz / 482 kapalı), ~41 s. Arka plan yükü her hücrede bir yük kullanıcısıyla; hücre doluluğu deney 44'ün aynı durumdaki hızlı model değeri (ana model, çekiliş 42). Ana hücrelerin ortalama doluluğu hedefin 0,01 içinde, tek bir hücrede en çok 0,05 fark. Araçlar deney 34'teki gibi; her araca bir kez çekilen araba kaybı.

ns-3 senaryosunda küçük bir değişiklik gerekti: hareket eden kullanıcı kendi `extra_loss_db` değerini (araba kaybı) almıyordu. Artık alıyor (`building-vertical-model.h`). Eskiyle aynılık: deney 34'ün hareketli test koşusu (R5) yeni programla tekrarlandı; 9 çıktı dosyasının hepsi birebir aynı.

Dört koşu (~41 s) birlikte 1,4–1,7 saat sürdü. Analiz deney 34'ün kuralıyla (`analiz45.py`, `analiz45.json`, şekil `yol45.png`): 10 m'lik yol parçası, oradan geçen araçlar bağlı değilse ya da ortalama sinyal kalitesi −6,7 dB'nin altındaysa "servissiz".

| | Rota A, kesinti yok | **Rota A, 130 kapalı** | Rota B, kesinti yok | Rota B, 482 kapalı |
|---|---|---|---|---|
| Servissiz yol, ns-3 | 4,5 / 16,7 km | **11,6 km** | 0,15 / 10,9 km | 0,57 km |
| Servissiz yol, hızlı model (aynı çekiliş) | 4,6 km | 11,8 km | 0,57 km | 0,84 km |
| En uzun kopukluk, ns-3 | 0,7 km | **1,35 km** | 0,13 km | 0,19 km |
| Bağlantısı en az bir kez kopan araç | 10 / 34 | **26 / 34** | 1 / 22 | 1 / 22 |
| Hücre geçişi, km başına | 2,9 | 4,3 | 4,5 | 3,9 |
| Başarısız geçiş | 2 | 9 | 0 | 0 |
| Ana hücrelerin doluluğu (hedef) | 0,21 (0,23) | 0,20 (0,23) | 0,21 (0,23) | 0,26 (0,27) |

- **ns-3 hızlı modeli doğruluyor:** rota A'da servissiz yol 4,5'e karşı 4,6 km ve 11,6'ya karşı 11,8 km.
- **130 kapanınca il yolunun 7 km'si daha servissiz kalıyor;** en uzun kopukluk 1,35 km (90 km/s ile ~1 dakika). 34 aracın 26'sının bağlantısı en az bir kez kopuyor.
- **482 kapanınca D240 neredeyse etkilenmiyor** (0,15'ten 0,57 km'ye).
- ns-3'te en uzun kopukluk hızlı modelinkinden uzun (1,35'e karşı 0,71 km): ns-3'te araç bağlantıyı kaybettikten sonra yeniden bağlanması zaman alıyor.
- Bu koşular ana modelle (araba kaybı açık) yapıldı; kayıpsız hâlin hızlı model sonucu yukarıdaki tabloda.
- Doluluk dört koşuda da hedefin 0,05 içinde.
