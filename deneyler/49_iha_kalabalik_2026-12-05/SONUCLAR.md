# Deney 49: Kesinti yokken kalabalık ve İHA, sonuçlar

5 Aralık. Hızlı model, 21:15, 3 anten çekilişi (42, 7, 99) ortalaması. Kurallar `KURALLAR.md`, kod `hizli49.py`, `cre49.py`,
şekil `sekil49.py` → `sekil49.png`. Ham sonuçlar `hizli49.json`, `cre49.json`.

## Ne yaptık

Gerçek KPI'da akşam en dolu saha olan SITE_000269'un kullanıcı sayısını ×1,5, ×2, ×3 yaptık (normalde yaklaşık 110 kişi;
×3'te 325). Hiçbir saha kapalı değil. Sonra İHA'ları birer birer ekledik.

## Ana sonuç (İHA aynı frekansta, en güçlü sinyale bağlanma)

Kalabalığın aldığı veri (istediğinin yüzde kaçı):

| Kalabalık | Kişi | İHA yok | 1 İHA | 3 İHA | 6 İHA | 12 İHA |
|---|---|---|---|---|---|---|
| ×1 (normal akşam) | ~110 | %100 | — | — | — | — |
| ×1,5 | ~160 | %95 | %97 | 2 İHA'da %99,6, durdu | | |
| ×2 | ~215 | %74 | %79 | %86 | %92 | %97 |
| ×3 | 325 | %49 | %54 | %60 | %66 | %75 |

- Kalabalık ne kadar büyük olursa olsun kimse servissiz kalmıyor. Kayıp hız kaybı: herkes bağlı ama istediği verinin bir kısmını alıyor.
- Şehrin geri kalanı neredeyse etkilenmiyor (bütün kullanıcıların aldığı veri ×3'te bile %94'ün üstünde).
- Her İHA kalabalığa 2–5 puan ekliyor. ×3'te 12 İHA bile normale döndürmüyor.
- Neden: kullanıcı en güçlü sinyale bağlanıyor. 269'un kendi anteni yakındaki herkese İHA'dan çok daha güçlü geliyor, bu yüzden
  bir İHA ancak 25–35 kişi alıyor; 12 İHA hepsi birlikte ~120 kişi. 269'un yükü ×3'te kapasitesinin 2,1 katından ancak 1,8 katına iniyor.
- İHA'lar 269'un 0,4–1,8 km çevresinde, kalabalığın kenarlarında duruyor. Seçilen yükseklikler 30 ile 120 m arasında karışık.

## Yan kontrol: ayrı frekans ve İHA'ya bağlanma avantajı

Aynı İHA yerleri, üç şekilde:
- **aynı frekans** (ana sonuç);
- **ayrı frekans**: İHA kendi frekansında, yerdeki ağla girişim yok (Deney 48'deki yan soru gibi);
- **bağlanma avantajı** (3GPP Rel-10'daki "cell range expansion"): kullanıcı bağlanacağı yeri seçerken İHA'yı 6 ya da 9 dB
  daha güçlüymüş gibi görüyor. Sinyal kalitesi gerçek sinyalden hesaplanıyor.

Kalabalığın aldığı veri:

| Durum | Aynı frekans | Aynı frekans + 9 dB | Ayrı frekans | Ayrı frekans + 6 dB | Ayrı frekans + 9 dB |
|---|---|---|---|---|---|
| ×2, 1 İHA | %79 | %83 | %81 | %84 | %88 |
| ×2, 3 İHA | %86 | %91 | %89 | %94 | **%98** |
| ×2, 12 İHA | %97 | %91 | %98 | %99 | %99 |
| ×3, 1 İHA | %54 | %56 | %55 | %58 | %61 |
| ×3, 3 İHA | %60 | %64 | %62 | %67 | %73 |
| ×3, 12 İHA | %75 | %81 | %78 | %86 | **%90** |

- **Ayrı frekans + avantaj en iyisi.** ×2 kalabalık 3 İHA ile neredeyse normale dönüyor (%98); ×3'te 12 İHA ile %90.
  İHA'ya geçen kişi sayısı 2–3 katına çıkıyor (×3, 12 İHA: 121 → 275 kişi).
- **Aynı frekansta avantaj zararlı olabiliyor.** İHA'ya geçen, sinyali zayıf kişiler yerdeki ağın girişimini yiyor:
  şehirdeki servissiz oranı %6,3'ten %7,4'e çıkıyor, ×2 ve 12 İHA'da kalabalığın verisi %97'den %91'e düşüyor.
  Yani avantaj ancak İHA ayrı frekanstaysa anlamlı.
- Ayrı frekans tek başına (avantajsız) 1–3 puan ekliyor; asıl farkı avantajla birlikte yapıyor.
- İHA yerleri avantajsız aramadan geldi. Avantaj için ayrıca yer aranırsa sonuç büyük ihtimalle biraz daha iyi olur; bu tablo temkinli.

## Kırsal ve şehir kesintisiyle karşılaştırma

- Kırsal kesinti: sorun sinyal (kimse kapsamıyor); 1 İHA bile büyük fark yapıyor.
- Şehir kesintisi: sorun kapasite; İHA'lar yavaş yavaş topluyor.
- Kalabalık (kesinti yok): sorun yine kapasite ama daha zor, çünkü yakında çalışan güçlü bir saha var ve kullanıcıları
  kendinde tutuyor. İHA'nın burada işe yaraması için kendi frekansı ve bağlanma avantajı gerekiyor.

## Bilinen sınırlar

- Kalabalık yalnızca 269'un kullanıcılarında artıyor; gerçekte komşu sahalara da taşar.
- Modelde sahada 3 hücre ve tek frekans var; gerçekte 269'da 22 hücre ve birkaç bant. Gerçek sahanın ek kapasitesi
  (başka bantlar) modelde yok, bu yüzden kayıplar gerçekte daha az olabilir.
- Ayrı frekans için ek 20 MHz'lik bir bant gerektiği varsayılıyor; bu bandın operatörde boş olup olmadığını bilmiyoruz.
- Hızlı model; ns-3 ile doğrulanmadı (şehir modeli ns-3'te bu bilgisayarda çalışmıyor).
