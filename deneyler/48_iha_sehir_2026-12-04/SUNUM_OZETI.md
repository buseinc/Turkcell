# Sunum özeti: İHA ile kesinti ve kalabalık desteği (Deney 47 kırsal, 48 şehir, 49 kalabalık)

5 Aralık sabahı. Tek sayfa. Sayılar hızlı modelden; kırsal İHA sonuçları ns-3 ile de doğrulandı (3 çekiliş) (aşağıda "Zayıf yanlar").

## Ne gösteriyoruz

Gerçek verilerle kurulmuş ağ modelinde bazı sahalar kapanınca kullanıcıların ne kadarının servissiz kaldığını ölçüyoruz.
Sonra İHA'ları tek tek ekleyip her İHA'nın ne kadar geri getirdiğini gösteriyoruz.
- Kırsal: Sındırgı depremi gecesindeki gerçek arızalar (482 ve 130 numaralı sahalar).
- Şehir: Balıkesir merkezde, en kalabalık noktanın çevresinde 4, 8 ve 16 sahayı biz kapatıyoruz (kesinti adım adım büyüyor).

## Ana sonuçlar

**Kırsal (deprem gecesi), kapanan sahanın kullanıcılarından servissiz kalanlar:**
- 482: İHA yokken %20 → 1 İHA %12 → 3 İHA %5.
- 130: %77 → 1 İHA %50 → 3 İHA %32 (yaklaşık 11–15 kişi; seyrek ve dağınık bir bölge).
- Saat fark etmiyor; sorun sinyalin ulaşmaması. İHA en yüksekte (120 m) en iyi sonucu veriyor.

**Şehir, 16 saha kapanınca (yaklaşık 900–1.500 kişi etkileniyor):**
- 15:30: servissiz %15 → 9 İHA ile %4. Aldıkları veri %57 → %80.
- 21:15: servissiz %14 → 11 İHA ile %4,5. Aldıkları veri %60 → %90.
- 4 saha kapanınca şehir bunu kendi kaldırıyor; 8 sahada kapasite sorunu başlıyor, 3–4 İHA yetiyor.
- İHA'lar dolu çalışıyor: bir İHA bir hücre kadar kapasite getiriyor, 16 sahanın (48 hücre) yerini tutamıyor.

**Sunmaya değer bulgu, kırsal ile şehir farkı:**
kırsalda İHA'nın işi **sinyali ulaştırmak**; az İHA yetiyor, yükseklik ve konum önemli, saat önemsiz.
Şehirde işi **kapasite eklemek**; çok İHA gerekiyor, yükseklik az fark ediyor, saat önemli (gündüz merkez daha kalabalık).
Yani kaç İHA gerektiği bölgenin türüne ve saate bağlı; tek bir kural her yere uymuyor.

**Ek bulgu, İHA'ya ayrı frekans:** aynı yerlere konan İHA'lar ayrı bir frekansta çalışırsa yer sahalarıyla birbirini bozmuyor
ve şehirde daha çok veri geri geliyor. 16 saha kapanınca servissiz kalanlar yaklaşık üçte bir azalıyor (21:15'te %4,5 → %2,8),
veri 5–6 puan artıyor (%90 → %96). 8 sahada 15:30'da 3 İHA ile veri %88 yerine %98. Ayrıntı: `SONUCLAR.md`, "Yan soru".

**Destek gereken yerler gerçek veride de var:** Balıkesir'de akşam 20–22 arası (pazartesi günleri) 1.151 hücrenin 57'si ortalama %70'in
üstünde dolu; bazı sahaların hücreleri %95 civarında. Yani kesinti olmasa bile akşam saatlerinde İHA ile kapasite eklemenin
anlamlı olacağı yerler gerçek KPI'da görülüyor.

**Kesinti yokken kalabalık (Deney 49):** akşam en dolu gerçek sahanın (SITE_000269) kullanıcılarını ×1,5, ×2, ×3 yaptık.
Kimse servissiz kalmıyor ama hız düşüyor: kalabalık istediği verinin ×2'de %74'ünü, ×3'te %49'unu alıyor.
- İHA aynı frekansta: ×2'de 3 İHA ile %86, 12 İHA ile %97; ×3'te 12 İHA ile ancak %75. Sahanın kendi anteni güçlü olduğu için
  kullanıcılar İHA'ya pek geçmiyor.
- İHA ayrı frekansta ve kullanıcılar İHA'ya 9 dB avantajla yönlendirilirse (3GPP'deki "cell range expansion"):
  ×2'de 3 İHA ile %98, ×3'te 12 İHA ile %90. Aynı frekansta bu yönlendirme ise girişim yüzünden zarar veriyor.
- Yani kesintide olduğu gibi kalabalıkta da İHA işe yarıyor, ama orada asıl fark ayrı frekans ve yönlendirmeyle geliyor.
  Ayrıntı: `../49_iha_kalabalik_2026-12-05/SONUCLAR.md`.

## Şekiller

- `sekil_iha_egri.png`: İHA sayısına göre kırsalda servissiz oranı, şehirde (15:30 ve 21:15) alınan veri.
- `sekil_iha_harita.png`: kesinti yok / kesinti / kesinti + İHA durumları haritada (kırsal 482 ve şehir 16 saha).
- `../49_iha_kalabalik_2026-12-05/sekil49.png`: kalabalıkta İHA sayısına göre alınan veri; aynı / ayrı frekans.

## Dayandığımız kaynaklar ve veriler

- Ağ modeli: gerçek saha konumları, gerçek KPI kullanıcı sayıları ve hücre doluluğu (Balıkesir ve Sındırgı).
- İHA'dan yere sinyal: Al-Hourani ve ark. 2014 (IEEE Wireless Commun. Letters). Şehirde "urban", kırsalda "suburban" parametreleri;
  "dense urban" ile de kontrol ettik, İHA'ların hepsi konunca sonuç neredeyse aynı.
- İHA verici gücü 38 dBm: 3GPP TS 36.104, orta menzilli baz istasyonu sınıfı.
- Uçuş yüksekliği 30–120 m: SHGM kuralları (400 ft sınırı).
- Bir İHA kullanıcıya hizmet verebilir sayılıyor: SINR ≥ −6,7 dB (LTE'nin en düşük CQI eşiği).

## Zayıf yanlar (sorulursa)

- Sayılar hızlı modelden. Kırsal İHA sonuçlarını ns-3 ile kontrol ettik (Deney 47, 14 koşu, 3 çekiliş): 482'de servissiz
  ortalama %15 → 3 İHA %3,2 (hızlı model %18 / %4,8); 130'da %74 → %33 (hızlı %77 / %36). Her koşuda kullanıcıların %98'inden
  fazlasında karar aynı.
  Şehirde ve kalabalıkta ns-3 bu bilgisayarda çalışmıyor (bellek yetmiyor); oralar yalnız hızlı model.
- İHA anteninin yönsüz (0 dBi) olduğunu ve İHA ile merkez arasındaki bağlantının sorunsuz olduğunu varsaydık.
- Şehirdeki kesinti ve kalabalığın büyüklüğü gerçek değil, bizim kurduğumuz senaryolar (başlangıç noktaları gerçek veri). Balıkesir'de gerçek kesintiler çok küçük çaplıydı.
- Kırsalda 130 bölgesinde hedef kişi sayısı az (11–15), yüzdeler oynak.
- İHA konumları sırayla seçiliyor (önce en iyi birinci, sonra ona göre ikinci); bu en iyi yerleşim olmayabilir. Daha iyi bir yerleşim en az bu kadar kazanç getirir, yani sonuçlarımız temkinli.
