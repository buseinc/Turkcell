# Deney 50: Operatör verisiyle İHA yeri, bilinen yöntemlerle karşılaştırma, modelin gerçek kesintiyle sınanması

5 Aralık. Sonuçlar görülmeden yazıldı. Kullanıcının onayını bekliyor. Hızlı model.
Amaç: makale için üç eksik. (1) Yeni katkı, (2) literatürle karşılaştırma, (4) modelin gerçek bir kesintide doğru davrandığının gösterilmesi.

## Bölüm 1: Yalnız operatörün bildiğiyle İHA yeri

**Soru:** Operatör kullanıcıların tam yerini bilmez. Elinde yalnız saha konumu, anten yönleri, hücre başına kullanıcı sayısı (KPI)
ve sahaya uzaklık dağılımı (TA) var. Yalnız bunlarla seçilen İHA yeri, her şeyi bilen aramadan (Deney 47/48) ne kadar kötü?

- **Operatörün gördüğü kullanıcılar:** kapanan sahanın her hücresi için o hücrenin KPI kullanıcı sayısı kadar "tahmini kişi".
  Uzaklıkları sahanın TA dağılımından (eşit aralıklı yüzdelikler, rastgele değil), yönleri hücrenin anten yönü ±60° içinde eşit aralıklı.
- **Operatörün sinyal tahmini:** aynı yol kaybı modeli, ama ortalama hâliyle: kişiye özel gölgeleme yok, görüş hattı çekilişi yok
  (olasılığıyla ağırlıklı ortalama kayıp), bina içi kaybın ortalaması.
- **Arama:** Deney 47 ile aynı ızgara, yükseklikler ve "birer birer ekle" kuralı. Tek fark, puan yalnız tahmini kişilerle hesaplanıyor;
  gerçek kullanıcılara hiç bakılmıyor (yükseklik seçimi de dahil).
- **Ölçüm:** seçilen yerler gerçek modelde (bütün çekilişler) değerlendirilir.
- **Durumlar:** kırsal 482 ve 130 (deprem gecesi, ana model, 10 çekiliş, 1–3 İHA). Sonra şehir 16 saha, 21:15 (3 çekiliş, Deney 48'in İHA sayısına kadar).
- **Dürüstlük notu:** modeldeki kullanıcıların uzaklıkları da TA'dan geliyor (yönleri rastgele). Yani TA'nın "doğru" olduğu
  modelde zaten varsayılıyor. Bölüm 1'in ölçtüğü şey şu: kişi kişi yer ve kişiye özel sinyal bilinmeden ne kadar kaybediliyor.

## Bölüm 2: Literatürdeki basit yöntemlerle karşılaştırma

Aynı durumlarda, aynı İHA sayısıyla (1, 2, 3; şehirde Deney 48'deki sayı), aynı ölçümle:

| Yöntem | Ne biliyor | Nasıl |
|---|---|---|
| Sahanın üstü | yalnız saha konumu | 1 İHA: kapanan sahanın tam üstü. n İHA: sahanın çevresinde, TA ortancası yarıçaplı çemberde eşit aralıklı |
| Kümeleme (k-ortalama) | kopan kullanıcıların tam yeri | kopan kullanıcılar n kümeye ayrılır, İHA'lar küme merkezlerine (literatürde en yaygın yöntem) |
| Rastgele | hiçbir şey | ızgaradan rastgele n nokta; 20 deneme ortalaması |
| Operatör verisiyle arama | KPI + TA + anten yönü | Bölüm 1 |
| Tam bilgiyle arama | her şey | Deney 47/48 sonuçları |

- **Ek (ilk kırsal sonuçlardan sonra eklendi, adil karşılaştırma için):** yukarıdaki kümeleme her çekilişin kullanıcılarını ayrı görüp
  her çekilişe ayrı yer seçiyor; aramalarımız ise 10 çekilişe tek yer seçiyor. Bu yüzden iki kümeleme daha:
  **tek yerleşimli kümeleme** (10 çekilişin kopan kullanıcıları birlikte kümelenir, tek yerleşim) ve **operatör verisiyle kümeleme**
  (Bölüm 1'in tahmini kişilerinden, ortalama modele göre kesintide servissiz kalacağı tahmin edilenler, kişi ağırlıklarıyla kümelenir).
  Kod `kirsal50b.py`.
- **Şehir ayrıntısı (koşudan önce eklendi, kod `sehir50.py`):** 16 saha, 21:15, 3 çekiliş, 1'den Deney 48'deki İHA sayısına (11) kadar.
  Şehirde sorun kapasite olduğu için ölçü öncelikle kapanan sahaların kullanıcılarının aldığı veri.
  Operatör araması: her yeni İHA, henüz bir İHA'ya geçmemiş tahmini kişilerden en çoğunu (İHA en güçlü sinyal ve SINR ≥ −6,7 dB)
  alacağı yere konur; 4 yükseklik. "Sahanın üstü" yerine: KPI'ya göre en kalabalık n kapalı sahanın üstü.
  Kümeleme: kapanan sahaların bütün kullanıcıları (yalnız servissizler değil; şehirde herkes hız kaybediyor), 3 çekiliş birlikte.
  Operatör verisiyle kümeleme: tahmini kişilerin hepsi, kişi ağırlıklarıyla. Bu üçü 60 m ve 120 m'de.
  Rastgele: 1, 3, 6 ve 11 İHA, 120 m, 20 deneme.
- İlk üç yöntemde yükseklik 120 m (kırsalda en iyisi; şehirde fark az çıkmıştı). Şehirde ayrıca 60 m'ye de bakılır.
- Kümeleme için kaynak: İHA yerleşiminde k-ortalama kullanan yaygın çalışmalar (ör. Galkin, Kibiłda, DaSilva 2016). Kaynak kontrolü yazımda yapılacak.

## Bölüm 4: Model gerçek bir kesintiyi doğru öngörüyor mu?

**Ana olay: saha 200, 27 Ekim 2025 (pazartesi) 11:15–16:30.** Bütün saha (14/14 hücre) 5,25 saat kapalı, elle kapatma,
depremden 11,6 saat önce. Kesintiden önce ~308 bağlı kullanıcı. Deprem etkisi yok; temiz bir doğal deney. 200 Sındırgı modelinde
(tampon saha); en yakın komşuları 206 (1,0 km) ve 204 (1,8 km).

- **Gerçek (KPI):** her yakın saha için, kesinti saatlerindeki bağlı kullanıcı, diğer iki pazartesinin (20 Ekim, 3 Kasım) aynı
  saatlerindeki ortalamayla karşılaştırılır. Artış = 200'den gelenler. "Taşınan pay" = komşulardaki toplam artış / 200'ün normal kullanıcısı.
  Geri kalanı servis alamayan (ya da bağlanmaktan vazgeçen) kişi sayılır.
- **Model:** aynı saatlerin tipik pazartesi yükü (Deney 47'deki gibi), 200 kapatılır. 200'ün kullanıcılarından komşulara geçen pay
  ve servissiz kalan pay; ayrıca hangi komşunun ne kadar aldığı.
- **Hesap ayrıntısı (koşudan önce eklendi):** saha kullanıcısı = hücrelerinin toplamı, 15 dakikalık dilimlerin ortalaması.
  Günler arası genel farkı çıkarmak için aynı fark kesintiden önceki sabahta da (07:00–10:45) hesaplanıp düşülür (fark içinde fark).
  Komşu = 200'e 12 km'den yakın sahalar. Gürültü düzeyi: aynı hesap iki referans pazartesi arasında yapılır (kesinti yokken çıkan "taşınma").
  Kod `gercek50.py`.
- **Karşılaştırma:** taşınan pay (model ve gerçek) ve komşular arası paylaşımın sırası.
- **Sınır:** 200 modelin kenarında; gerçek komşularından bazıları modelde yoksa bu ayrıca yazılır. KPI'daki "bağlı kullanıcı"
  ortalama anlık sayıdır; model kişileri de aynı tanımla (KPI'ya ayarlı) kuruldu.

**Yan olay: 482, 28 Ekim.** Önce 02:30–04:30 bütün saha arızada (otomatik), sonra 05:30'dan itibaren bir hücre elle kapalı (~19 saat).
Depremden sonra olduğu için bölgede herkesin trafiği zaten değişiyor; karşılaştırma uzak sahalarla düzeltilerek yapılır (bölgedeki
genel artış çıkarılır). Tek hücreli kesinti için model: yalnız o hücre kapatılır, 482'de kalan kullanıcı payı gerçek %61 ile karşılaştırılır.
Yan olay olduğu için temkinli yorumlanır.

## Bilinen sınırlar

- Hepsi hızlı model; ns-3 bu aşamada yok (kırsalda hızlı model ns-3 ile kişilerin %98'inde aynı kararı veriyor, Deney 47).
- Operatör yöntemi bizim kurduğumuz bir yöntem; gerçek operatör araçları daha fazla veri kullanabilir (sürüş testleri, MDT ölçümleri).
- Bölüm 4'te tek bir temiz olay var; genelleme için az. Sonuç "bir örnekte tuttu / tutmadı" diye anlatılır.
