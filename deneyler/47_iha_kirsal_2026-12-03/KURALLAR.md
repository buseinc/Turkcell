# Deney 47: Kırsalda İHA ile servisi geri getirmek, kurallar

3 Aralık. Sonuçlar görülmeden yazıldı. Ayarları kullanıcı Claude'a bıraktı; gerekçeleri aşağıda.
Kural: mümkün olan her ayar bir standarttan ya da yaygın kabul görmüş bir kaynaktan gelir; olmayanlar açıkça varsayım diye yazılır.
Kaynak kontrolü 3 Aralık'ta yapıldı; sonucu "Kontrol" sütununda.

## Soru

Sındırgı'da 130 ya da 482 çökünce, havada duran İHA baz istasyonu (1–3 tane) servisi ne kadar geri getirir?
İHA'yı nereye ve kaç metreye koymak gerekir?

## Temel model

Deney 44 (Sındırgı, düzeltmesiz) ve 45 (yollar) olduğu gibi: kullanıcılar, yük, iki hâl (bina içi/araba kaybı açık ve kapalı),
servis sınırı, 10 anten çekilişi, yerdeki sahalar için 38.901. Değişen tek şey: kapanan sahanın yerine İHA eklenmesi.

## İHA ayarları

| Ayar | Seçim | Gerekçe | Kontrol |
|---|---|---|---|
| Havadan yere yol kaybı (ana) | Al-Hourani vd. 2014, banliyö ortamı | İHA baz istasyonu → yerdeki kullanıcı için yazılmış, en yaygın model; ITU-R P.1410'a dayanıyor; görüş hattı olasılığı İHA'yı görme açısına bağlı. Kırsal ayarı yok, en seyrek ortam olan banliyö en yakını. | Banliyö a = 4,88, b = 0,43 iki ayrı makalede aynı (Abu Zaid vd. 2024, arXiv:2408.15009; ITU tablosu); η görüş hattı 0,1 dB, görüş yok 21 dB (2 GHz) bir makalede aynı büyüklükte. Asıl makale okunamadı. |
| Havadan yere yol kaybı (yan) | 3GPP TR 38.901 RMa, baz istasyonu yüksekliği = İHA yüksekliği | Kötümser uç: görüş hattı olasılığı yüksekliğe bağlı değil. RMa 10–150 m baz istasyonu yüksekliğinde geçerli. | 10–150 m: 38.901 RMa tablosunu aktaran iki makale (arXiv:1703.10300, 1708.02557). Belgenin kendisi okunamadı. |
| Görüş hattı ve gölgeleme | Her kullanıcı için görüş hattı var/yok, Al-Hourani'nin olasılığıyla çekilir; o duruma ait η eklenir. Ek gölgeleme yok. | Modelin iki durumlu okunuşu; yerdeki modelde de görüş hattı kullanıcı başına çekiliyor. Kaynaksız bir dalgalanma eklemiyoruz. Yan modelde 38.901'in kendi gölgelemesi var. | — |
| Yükseklik | 30–120 m, 10 m aralıkla (hızlı model); en iyisi ve 120 m ns-3'te | Alt: binaların ve ağaçların üstü. Üst: SHGM İHA yönetmeliğinin 120 m sınırı. Al-Hourani'de en iyi yükseklik çıkar; tarama bunu yakalar. | SHGM SHT-İHA Rev-05 metninde 400 ft eşiği geçiyor; PDF'in yazı tipi yüzünden madde tam okunamadı. 120 m (400 ft) birçok ülkede de aynı. |
| Verici gücü | 38 dBm | 3GPP TS 36.104'te orta menzilli baz istasyonu sınıfının üst sınırı; İHA'ya takılabilecek küçük hücre boyutu. | Doğrulandı: TS 36.104 madde 6.2, orta menzil ≤ 38 dBm, yerel alan ≤ 24 dBm. |
| Anten | Her yöne eşit, 0 dBi | **Varsayım.** 36.777'de olduğunu doğrulayamadık; İHA'lar için her yöne eşit anten 3GPP RAN4 tartışmalarında da temel seçenek olarak öneriliyor. | doğrulanamadı |
| Frekans | Yerdeki ağla aynı: 1800 MHz bandı, 20 MHz | Modelin tek frekansı; İHA ile komşular arasındaki girişim hesaba girer (kötümser yönde). | — |
| Şebekeye bağlantı | İdeal | **Varsayım.** ns-3'te baz istasyonları merkeze zaten ideal bağlı. | — |
| İHA sayısı | 1, 2, 3 | Birden fazla İHA birer birer eklenir: her yeni İHA, öncekiler yerindeyken en çok kullanıcıyı geri getiren yere konur. | — |

## Yer arama

- Hızlı model: kapanan sahanın 6 km çevresinde 250 m aralıklı ızgara, her yükseklikte.
- Hedef kullanıcılar: normal günde kapanan sahadan **servis alan** kullanıcılar. Normal günde de servissiz olanlar
  hedefe girmez (onlar için zaten kapsama yok; İHA'nın işi kesintiyle kopanları geri bağlamak). Bu kullanıcılar için
  normal günde servissiz oranı tanım gereği %0.
- Önce bütün ızgara kaba bir hesapla (yükler sabit) puanlanır: hedef kullanıcılardan kaçının sinyal kalitesi servis
  sınırının üstünde. En iyi 5 nokta tam hızlı modelle (yükler çözülerek) hesaplanır; sıralama: hedef kullanıcılarda
  servissiz oranı, eşitse bütün kullanıcılarınki.
- Yeni İHA bir öncekine göre bu sıralamada iyileşme getirmiyorsa eklenmez, arama durur.
- 2. ve 3. İHA yalnız 1. İHA'nın en iyi yüksekliğinde ve 120 m'de aranır (süre).
- En iyi yerleşim ve 120 m'deki yerleşim ns-3'te doğrulanır. Ana sonuçlar ns-3'ten.
- Sıra: önce 130 (il yolu ve kullanıcılar), sonra 482.

## ns-3 doğrulaması (5 Aralık, sonuçlardan önce yazıldı)

- Kod `run47.py` (WSL), girdiler `hazirla47.py`. Ana model, çekiliş 42, deprem gecesi yükü, 1.473 kullanıcı, 4 s.
- Radyo Deney 44 ile aynı (kule 35 m). Gölgelenme ve görüş değişim mesafesi kırsal değerler: 120 m / 60 m,
  hızlı modelle aynı. Deney 44'ün ns-3 koşuları 50 m / 50 m ile yapılmıştı, bu yüzden "İHA yok" koşuları da yeniden alınıyor.
- Koşular: 482 kapalı ve 130 kapalı; her biri için İHA yok, 1 İHA, 3 İHA. İHA yerleri hızlı modelin seçtiği yerler (hepsi 120 m).
- Karşılaştırma: hedef kullanıcılarda (normal günde kapanan sahadan servis alanlar, hızlı modelin tanımı) servissiz oranı,
  ns-3 ile hızlı model yan yana; kişi kişi aynı karar oranı.
- Saat farkı (04/15/21) ns-3'te koşulmuyor; hızlı modelde saat fark etmediği için gerekmiyor.

## ns-3 ek çekilişler (7 Aralık, sonuçlardan önce yazıldı)

- Amaç: makale için güven aralığı. Çekiliş 7 ve 99 (anten yönleri, kullanıcı yerleri ve gölgelenme alanı çekilişe göre değişir;
  ns-3'te gölgelenme tohumu çekilişle aynı). İHA yerleri aynı (hızlı modelin 10 çekilişe birlikte seçtiği yerler).
- Koşular: 482 ve 130 kapalı; İHA yok ve 3 İHA. 8 koşu, 4 paralel. Ayarlar yukarıdaki ns-3 doğrulamasıyla aynı.
- Rapor: üç çekilişin (42, 7, 99) ortalaması ve en küçük–en büyük değeri, ns-3 ile hızlı model yan yana.

## Yük (saat)

- Deprem gecesi: 27 Ekim depremi sonrası (deney 44 ile aynı).
- Tipik pazartesi, üç saat (deney 39'daki günler: 20 Eki, 3 Kas, 27 Eki depremden önce; o saatin dört 15 dakikası):
  **04:00** (Sındırgı'da en sakin), **15:00** (bağlı kişi en çok), **21:00** (veri kullanımı en çok).
  Saatler Sındırgı'nın kendi eğrisinden seçildi (3 Aralık): hücre başına 7,5 / 20,6 / 18,6 kişi; deprem gecesi 21,3.

## Ölçütler

- Hedef kullanıcılarda servissiz oranı: kesinti yok / kesinti, İHA yok / kesinti + İHA.
- 130 için ayrıca il yolunda servissiz km ve en uzun kopukluk (deney 45 yöntemi).
- Başarı: kesinti öncesi düzeye dönmek.

## Bilinen sınırlar

- Al-Hourani'de kırsal ortam yok; banliyö en yakın seçenek.
- 3GPP TR 36.777 yerdeki kuleye bağlanan İHA (havadaki telefon) için, bizim durumun tersi; yol kaybı için kullanılmıyor.
- İHA'nın bataryası, rüzgârı, hareketi yok; sabit duruyor. Hareket ve rota sonraki aşama.
- Şebekeye bağlantı ideal; gerçekte İHA'nın bağlantısı da kurulması gereken bir halka.
