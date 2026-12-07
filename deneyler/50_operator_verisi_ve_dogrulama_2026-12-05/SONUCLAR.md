# Deney 50: sonuçlar

5 Aralık. Kurallar `KURALLAR.md`.

## Bölüm 1 ve 2: Operatör verisiyle İHA yeri ve bilinen yöntemler (kırsal)

Kod `kirsal50.py`, `kirsal50b.py`, sonuç `kirsal50.json`. Deprem gecesi, ana model, 10 çekiliş; ölçü: kapanan sahadan
normalde servis alanlardan servissiz kalanlar. Basit yöntemlerde yükseklik 120 m.

| Yöntem | Ne biliyor | 482: 1 / 2 / 3 İHA | 130: 1 / 2 / 3 İHA |
|---|---|---|---|
| İHA yok | | %20 | %77 |
| Rastgele yer (20 deneme ortalaması) | hiçbir şey | %19 / %18 / %18 | %65 / %55 / %54 |
| Sahanın üstü, sonra çevresinde çember | saha konumu | %14 / %12 / %9 | %54 / %68 / %63 |
| Operatör verisiyle kümeleme | KPI + TA + anten yönü | %12 / %9 / %8 | %53 / %53 / %49 |
| **Operatör verisiyle arama** | KPI + TA + anten yönü | %14 / %10 / %7 | %54 / %47 / %45 |
| Kümeleme, tek yerleşim | kopan kullanıcıların yeri | %12 / %8 / %6 | %53 / %46 / %39 |
| **Tam bilgiyle arama** (Deney 47) | her şey | %12 / %8 / %5 | %50 / %41 / %32 |
| Kümeleme, her çekilişe ayrı yer | her çekilişte kopanların yeri | %12 / %7 / %4 | %52 / %35 / %23 |

**Okuma:**
- **Tek yerleşim seçen yöntemler içinde en iyisi tam bilgiyle arama.** Literatürdeki kümeleme 482'de neredeyse aynı,
  130'da 2–3 İHA'da 5–7 puan geride.
- **Son satır adil değil, üst sınır gibi okunmalı:** her çekilişte (yani her olası gerçeklikte) kopan kişileri tek tek bilip
  her birine ayrı yer seçiyor. Gerçekte kimse bunu bilemez. Yine de şunu gösteriyor: kopan kişilerin tam yerini bilmek
  130 gibi dağınık bir bölgede çok değerli (3 İHA'da %32 yerine %23).
- **Operatör verisi işe yarıyor.** Operatörün bildikleriyle seçilen yer rastgeleden ve "sahanın üstüne koy"dan açıkça iyi.
  482'de tam bilgiye 1–3 puan yakın. 130'da fark büyüyor (3 İHA'da %45'e karşı %32): kullanıcılar uzak ve dağınık,
  ortalama sinyal tahmini kimin kopacağını orada iyi seçemiyor.
- Operatör tarafında arama ile kümeleme birbirine yakın; ikisinin de diğerinden hep iyi olduğu yok.
- **Ortalama sinyal tahmini iyimser:** operatörün tahmini, 482 kapanınca kullanıcıların yalnız %7'sinin kopacağını söylüyor
  (gerçek modelde %20). Kişiye özel gölgeleme ve bina kaybı bilinmeyince kayıplar küçük görünüyor. 130'da tahmin %85, model %77.
- **"Sahanın üstü" 1 İHA için kötü değil** (482'de %14), ama İHA sayısı artınca çember yerleşimi işe yaramıyor, 130'da kötüleşiyor.

**Makale için anlamı:** operatörün zaten topladığı verilerle (KPI, TA, anten yönü) İHA yeri seçmek, kırsalda kaybın büyük kısmını
geri getiriyor ve basit yöntemlerden iyi. En büyük açık, kopan kişilerin nerede olduğunun bilinmemesi; dağınık bölgelerde
(130) bunu daha iyi tahmin etmek (örneğin hücre bazlı ölçüm verisiyle) en çok kazanç getirecek yer.

## Bölüm 1 ve 2: şehir (16 saha kapalı, 21:15)

Kod `sehir50.py`, sonuç `sehir50.json`. 3 çekiliş. Ölçü: kapanan sahaların kullanıcılarının aldığı veri (normal = %100) ve
servissiz kalanlar. İHA yokken: veri %60, servissiz %14.

| Yöntem | Ne biliyor | 1 İHA | 3 İHA | 6 İHA | 11 İHA |
|---|---|---|---|---|---|
| Rastgele (120 m) | hiçbir şey | %62 / %14 | %62 / %14 | %64 / %13 | %65 / %12 |
| Operatör verisiyle kümeleme (120 m) | KPI + TA + anten yönü | %64 / %10 | %68 / %11 | %70 / %10 | %75 / %9 |
| Kümeleme (120 m) | kullanıcıların yeri | %63 / %10 | %70 / %10 | %71 / %10 | %77 / %7 |
| Operatör verisiyle arama | KPI + TA + anten yönü | %63 / %10 | %68 / %10 | %76 / %9 | %80 / %10 |
| **En kalabalık sahaların üstü (120 m)** | KPI kullanıcı sayısı | %63 / %13 | %69 / %10 | %76 / %9 | **%86 / %8** |
| **Tam bilgiyle arama** (Deney 48) | her şey | %63 / %10 | %69 / %8 | %78 / %6 | **%90 / %4,5** |

Hücrelerde: alınan veri / servissiz kalan. 60 m'de basit yöntemler hep daha kötü (11 İHA'da kalabalık sahalar %80, kümeleme %72).

**Okuma:**
- **En iyisi yine tam bilgiyle arama** (11 İHA'da %90 veri, %4,5 servissiz).
- **Şehirde en iyi operatör yöntemi en basiti:** İHA'ları KPI'ya göre en kalabalık kapanan sahaların tam üstüne, 120 m'ye koymak.
  11 İHA'da %86 veri, %8 servissiz; tam bilgiye 4 puan yakın. Şehirde sorun kapasite olduğu için İHA'yı kalabalığın
  ortasına koymak yetiyor; nereye "sinyal ulaştırılacağını" bulmak gerekmiyor.
- **Benim operatör aramam şehirde zayıf** (%80): her İHA'nın kaç kişi alacağını sayıyor ama İHA dolunca o kişilere ne kadar veri
  düşeceğini hesaba katmıyor. Kapasite sorununda yanlış ölçü. Kırsalda (sorun sinyal) bu ölçü doğruydu.
- **Literatürdeki kümeleme şehirde kalabalık sahalardan kötü** (%77): küme merkezleri sahaların arasına düşüyor, kalabalığın
  yoğun olduğu sahaların üstü kaçıyor.
- Servissiz oranında tam bilgi açık ara önde (%4,5'e karşı %8–10): kopan kişileri kurtaracak yerleri ancak kişileri bilen arama buluyor.

## Genel sonuç (kırsal + şehir)

- Tam bilgiyle arama her yerde en iyisi; literatürdeki kümeleme ondan geride ya da eşit.
- Yalnız operatör verisiyle iyi sonuç alınabiliyor, ama doğru kural bölgeye göre değişiyor:
  **kırsalda** kopacak kişilere sinyal ulaştıran arama (482'de tam bilgiye ~2 puan yakın),
  **şehirde** en kalabalık sahaların üstü (tam bilgiye ~4 puan yakın).
  Bu, Deney 47/48'deki "kırsalda sorun sinyal, şehirde kapasite" bulgusuyla aynı yönde.
- Operatörün en zayıf olduğu yer dağınık kırsal (130): kopan kişilerin nerede olduğu bilinmeyince 3 İHA'da 13 puan kayıp.

## Bölüm 4: Model gerçek bir kesintiyi doğru öngörüyor mu? (saha 200, 27 Ekim 2025)

Kod `gercek50.py`, sonuç `gercek50.json`.

**Gerçekte ne oldu (KPI):** 200'ün normalde o saatlerde ~361 bağlı kullanıcısı var. Kesinti boyunca 32'ye iniyor
(hücrelerin erişilebilirliği ortalama %5). Komşularda aynı saatlerde kullanıcı arttı:

| Saha | Uzaklık | Gerçek artış (kişi) | 200'ün normal kullanıcısına oranı | Model: 200'ün kullanıcılarından buraya geçen |
|---|---|---|---|---|
| 206 | 1,0 km | +83 … +105 | %23–29 | %43 |
| 204 | 1,8 km | +108 … +109 | %30 | %23 |
| 224 | 5,0 km | +33 … +39 | %9–11 | %6,5 |
| 198 | 4,8 km | +2 … +10 | %1–3 | %3,4 |
| 554 | 6,4 km | 0 | %0 | %4,6 |
| 12 km'den uzak sahalar | | ±10 içinde | — | ~%1 |

İlk sayı "fark içinde fark" (sabahki gün farkı düşülmüş), ikincisi düz fark. İki normal pazartesi arasında aynı hesap
yalnız %2,4'lük bir "sahte taşınma" veriyor; yani yukarıdaki artışlar gürültü değil.

**Taşınan pay:**

| | Gerçek | Model |
|---|---|---|
| 200'ün kullanıcılarından komşulara geçen | %63–72 (sahada kalan 32 kişi düşülürse %69–79) | %82 |
| Geçemeyen | %28–37 (kalan düşülürse %21–31) | %18 servissiz |

**Okuma:**
- **Kullanıcıların nereye gittiği tutuyor.** Gerçekte de modelde de yükün büyük kısmını en yakın iki saha (206 ve 204) alıyor,
  üçüncü sırada 224 geliyor, uzak sahalar neredeyse hiç almıyor. İki yakın saha arasındaki paylaşım farklı: gerçekte eşit,
  modelde 206 daha çok alıyor (modelde anten yönleri rastgele çekiliyor; gerçek yönler bilinmiyor).
- **Geçebilen pay yakın.** Model %82, gerçek %69–79 (kalan 32 kişi düşülünce). Model biraz iyimser; fark birkaç on kişi.
- Gerçekte "geçemeyen" kişilerin hepsi servissiz demek değil: KPI'daki sayı o anda bağlı olanlar; kesintide bir kısmı telefonu
  kullanmayı bırakmış ya da Wi-Fi'ye geçmiş olabilir. Bu yüzden gerçek "geçemeyen" payı bir üst sınır.
- Tek bir olay; genel bir doğrulama değil, "gerçek bir kesintide model doğru yönde ve yakın büyüklükte" kanıtı.

**Deney 38 ile ilişkisi:** aynı olaya Deney 38'de eski modelle (mesafe düzeltmeli) farklı bir yöntemle bakılmıştı: gerçekte eksilen
kullanıcıların %67'si (± 12) en yakın 6 sahada, eski model %88. Buradaki gerçek değer (%63–72) onunla aynı; bugünkü model (%82)
gerçeğe eskisinden daha yakın.

**Sınırlar:** 200 modelde tampon saha ve modelde 3 hücreli; gerçekte 14 hücresi (birkaç bant) var. Pay olarak karşılaştırdık.
Modelde kullanıcı sayısı KPI'ya ayarlı ama kişi sayısı oranla ölçeklenmiş (hücre başına).
