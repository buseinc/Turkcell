# Deney 48: Şehirde büyüyen kesinti ve İHA, kurallar

4 Aralık. Sonuçlar görülmeden yazıldı. Görülen tek şey sahaların yeri ve saatlik kullanıcı sayıları (merkezi seçmek için).

## Soru

Balıkesir merkezde kesinti alanı büyüdükçe (4, 8, 16 saha) kaç kişi servissiz kalır, İHA'lar bunun ne kadarını
geri getirir, kaç sahadan sonra İHA'lar yetmez? Saat (kalabalık / veri zirvesi) sonucu değiştirir mi?

Gerçek şehir kesintileri çok küçük (hücre zamanının %0,1–1'i, deney 39 verisi), bu yüzden kesinti yapay ve adım adım büyütülüyor.

## Temel model

Deney 43'ün şehir modeli olduğu gibi (deney 40/42 ayarları): 94 saha (83 ana), kullanıcının yerine göre UMa/RMa, standarttaki
bina/araba kaybı, 25 m kule, anten 36.814, EVM %8, gerçek kullanıcı sayısı ve KPI PRB'sine göre ayarlanan trafik,
3 anten çekilişi (42, 7, 99; deney 40'ın yan durumlardaki sayısı, süre yüzünden: kurulum çekiliş başına ~35 dk). Mesafe düzeltmesi yok.

## Kesinti

- **Merkez:** 1 km çevresinde en çok kullanıcı olan ana saha: **SITE_000120** (15:30'da 1 km içinde 17 saha, ~1.630 kişi).
- **Kapanan sahalar:** merkeze en yakın 4, 8, 16 ana saha (bütün hücreleriyle). 1–2 saha yok: deney 43'te şehir tek sahayı zaten kaldırıyordu. Bölgesel bir çöküşü (deprem, elektrik) canlandırır.
- Aynı saha listeleri iki saatte de kullanılır.

## Saatler

15:30 (bağlı kişi en çok) ve 21:15 (veri kullanımı en çok), deney 39/43'teki saatler. 08:45 süre yüzünden dışarıda;
gece saati şehir modelinde hazır değil.

## İHA ayarları

Deney 47 ile aynı (38 dBm, her yöne eşit 0 dBi anten, aynı frekans, ideal bağlantı, sabit duruş, 30–120 m). Farklar:

| Ayar | Seçim | Gerekçe |
|---|---|---|
| Havadan yere yol kaybı (ana) | Al-Hourani vd. 2014: şehir ortamındaki kullanıcıya **şehir** (a 9,61, b 0,16, η 1 / 20 dB), kırsal ortamdaki kullanıcıya **banliyö** (4,88 / 0,43 / 0,1 / 21 dB) | Kullanıcının ortamı yerdeki modelde zaten UMa/RMa diye ayrılıyor; aynı ayrım. Değerler deney 47'deki banliyö değerleriyle aynı tablodan. |
| Havadan yere yol kaybı (yan) | Al-Hourani **yoğun şehir** (12,08 / 0,11 / 1,6 / 23 dB) bütün kullanıcılara | Kötümser uç. 38.901 UMa'nın baz istasyonu yüksekliği 25 m'de sabit, İHA için kullanılamıyor. |
| İHA sayısı | Birer birer, en çok 12; yeni İHA iyileştirme getirmezse durur | Deney 47'deki kural. |

## Yer arama

- Izgara: merkezden, en uzak kapanan sahanın uzaklığı + 2 km yarıçapta, 150 m aralık.
- Hedef kullanıcılar: normal günde kapanan sahalardan servis alanlar.
- Şehirde kesintide neredeyse herkes bir komşuya bağlanıyor; asıl kayıp kapasite (dolu hücreler, az veri). Bu yüzden
  kaba puanlama (yükler sabit): İHA'ya geçip servis alacak kullanıcılardan, şu an servissiz hedef kullanıcı ya da dolu
  hücrede olanların sayısı. En iyi 10 nokta tam hızlı modelle; sıralama: hedef kullanıcılarda servissiz oranı, eşitse
  bütün kullanıcıların aldığı toplam veri (çok olan iyi).
  (4 Aralık deneme koşusundan sonra: ilk sürüm yalnız servissizlere bakıyordu; şehirde bütün noktalar eşit puan aldı ve
  İHA rastgele bir yere gitti.)
- Yükseklikler 30, 60, 90, 120 m (süre); her İHA için dördü de denenir.
  (4 Aralık ilk tam taramadan sonra: 5 nokta ve sonraki İHA'lar için yalnız 2 yükseklik, 15:30 / 8 sahada 2. İHA için iyi yeri
  (kaba sırada 12., 30 m) kaçırıyordu.)

## Ölçütler

- Hedef kullanıcılarda servissiz oranı: İHA yok / 1, 2, ... İHA.
- Hedef kullanıcıların aldığı veri (normal güne göre); şehirde kapasite de sınır olabilir.
- İHA hücrelerinin doluluğu, bölgede dolu hücre sayısı.
- Her kesinti büyüklüğü için: kesinti öncesine yakın düzeye (hedefte servissiz ≤ %5) kaç İHA ile dönülüyor, ya da dönülemiyor.

## Bilinen sınırlar

- **ns-3:** Deney 43'te gerçek kullanıcı sayısıyla (6.244) şehir koşusu bu bilgisayarda yapılamadı (bağlanma 2,5 saat, bellek yetmedi).
  Bu deney şimdilik yalnız hızlı model. ns-3 doğrulaması ancak küçültülmüş bir bölgeyle mümkün; ayrıca kararlaştırılacak.
- Al-Hourani değerleri 2 GHz için; model 1,85 GHz.
- İHA bataryası, rüzgâr, hareket, İHA'nın şebekeye bağlantısı yok.
- 08:45 ve gece saatleri yok.

## Yan soru: İHA ayrı frekansta (4 Aralık, ilk tam taramanın yerleşimleriyle yapılan denemeden sonra eklendi)

- Aynı İHA yerleşimleri (arama aynı frekansla yapıldı), İHA'lar ayrı bir 20 MHz LTE taşıyıcısında hesaplanır.
- İki ayrı sistem: kullanıcı RSRP'si güçlü olan taşıyıcıya bağlanır; yer ve İHA hücreleri birbirine girişim yapmaz,
  İHA'lar kendi aralarında yapar. Güç, yol kaybı, trafik aynı. Kod `ayri_frekans48.py`.
- Gerekçe: kesintide kapanan sahaların taşıyıcıları o bölgede boşta kalıyor; operatörün birden fazla LTE bandı var.
  Hangi bandın kullanılacağı **varsayım**; model tek frekanslı (1800 MHz) yol kaybıyla hesaplıyor.
