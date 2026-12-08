# Proje rehberi: Turkcell verisiyle LTE şebeke modeli ve İHA desteği

8 Aralık 2026. Projeyi hiç bilmeyen birinin (insan ya da yapay zekâ) her şeyi öğrenmesi için yazıldı.
Kısa durum ve sıradaki iş: `DEVAM_NOTU.md`. Çalışma kuralları: `CLAUDE.md`. Sunucu kurulumu: `SUNUCU_KURULUM.md`.
Denenip bırakılan yollar: `DENENENLER.md`. Taslağın bugünkü hâli: `ana_proje/main2.tex` (bölüm "Sistemin şu anki hâli").

---

## 1. Amaç

- Turkcell'in Balıkesir'deki LTE şebekesinin **temsili** bir kopyasını, operatör verisinden beslenerek kurmak. Birebir kopya
  iddiası yok; bilinmeyenler açık varsayımlarla ve tekrarlı çekilişlerle (anten yönleri gibi) kapatılıyor.
- Bu modelde şunları göstermek: deprem ve kesinti anında şebeke ne olur, kim servissiz kalır, İHA (havadaki baz istasyonu)
  bunun ne kadarını geri getirir, İHA'lar nereye ve kaç tane konmalı.
- Hedef: bir IEEE konferans makalesi. Danışman: Evşen Yanmaz Adam.

## 2. Veri

| Veri | İçinde ne var | Ne için kullanılıyor |
|---|---|---|
| Saha koordinatları (`ana_proje/cell_site_coordinates/`) | sahaların yeri, hücre–saha eşlemesi | ağın yerleşimi |
| KPI (`ana_proje/LTE Main KPI_*/`, 2025, 10 gün) | hücre başına 15 dakikalık bağlı kullanıcı, PRB doluluğu, erişilebilirlik | kullanıcı sayısı, yük, gün içi eğri, gerçek kesintiler |
| Experia (`ana_proje/experia/experia.xlsx`, Haziran 2026) | hücre başına sinyal gücü ve kalitesi (ortanca), TA kayıtları | modelin doğrulanması, kullanıcıların kuleye uzaklığı |
| Açık kaynak | CellMapper (1800 MHz, 20 MHz), OpenStreetMap (yollar, kıyı), 3GPP standartları | ayarlar |

- Önemli ilke: ölçüm modele **girdi** olarak verilir (kaç kişi var, ne kadar uzaktalar, hücre ne kadar dolu). Modelin ayarları
  ölçüme uysun diye **değiştirilmez**. Experia'nın sinyal değerlerine yalnız sonuçta bakılıp ne kadar tuttuğu söylenir.
- KPI, bir hücrenin kapanmasının arıza mı yoksa operatörün kapatması mı olduğunu da ayırıyor.
- **Operatör verisi gizli:** GitHub'a ya da herkese açık bir yere konmaz (bkz. `CLAUDE.md`).
- Turkcell'den ek bilgi gelmeyecek (bantlar, anten yönleri, eğim, Experia'nın SINR tanımı). Bunlar kalıcı sınırlar.

## 3. Bölgeler

- **Sındırgı (kırsal):** depremlerin olduğu yer (10 Ağustos ve 27–28 Ekim 2025). 16 ana + 8 komşu = 24 saha.
  Deprem anı yükünde 1.473 kullanıcı.
- **Balıkesir merkez (şehir):** ilin en kalabalık yeri. Merkezden 8 km içindeki 83 saha ve kenardaki 11 saha, toplam 94
  (56 şehir, 38 kırsal). 15:30'da yaklaşık 6.200 kullanıcı.
- **Edremit kıyısı:** 48 saha (27 şehir, 21 kırsal). Yan bölge.
- Saha şehir mi kırsal mı: en yakın 3 sahaya ortalama uzaklık 931 m'den kısaysa şehir (3GPP'nin 500 m ve 1.732 m saha
  aralıklarının ortası). Kullanıcının sinyali bulunduğu yerin formülüyle hesaplanır. Kenardaki sahalar çalışır ama sonuçlarda sayılmaz.

## 4. Model ayarları

| Ayar | Değer | Kaynak |
|---|---|---|
| Frekans | 1800 MHz, 20 MHz, tek frekans | CellMapper; hangi hücre hangi bantta bilinmiyor |
| Saha başına hücre | 3 | varsayım |
| Verici gücü | 49 dBm | 3GPP TR 36.814 |
| Anten | 3GPP makro deseni, 65°, 15 dBi | 3GPP TR 36.814 |
| Eğim | 6° | bilinmiyor, taslaktaki değer |
| Anten yönleri | rastgele, 10 çekiliş (şehirde süre yüzünden çoğu yerde 3: 42, 7, 99) | bilinmiyor |
| Yayılım | şehirde UMa, kırsalda RMa | 3GPP TR 38.901 |
| Kule yüksekliği | şehir ve Edremit 25 m, Sındırgı 35 m | 3GPP |
| Gölgeleme | şehirde 7 dB, kırsalda 4–8 dB; yerden yere yumuşak değişen | 3GPP TR 38.901 |
| Bina içi ve araç kaybı | şehirde %80 bina içinde; kırsalda yarısı bina içi, yarısı araçta | 3GPP TR 38.901 |
| Verici kusuru (EVM) | %8 (sinyal kalitesi yakında ~22 dB'de takılır) | 3GPP TS 36.104 |
| Boş hücrenin sinyali | gücün %4,8'i (referans sinyali hep gider) | LTE yapısı |
| Zamanlayıcı | ihtiyaca göre kaynak veren proportional fair | ns-3'ünkü değiştirildi |
| Hücre değiştirme (araçlar) | yeni hücre 256 ms boyunca 3 dB güçlü kalırsa | ns-3 |
| Servis yok | SINR −6,7 dB altı ya da bağlanamama | LTE'nin en düşük CQI'si |

**Kullanıcılar ve trafik:**
- Uzaklık Experia'nın TA kayıtlarından (1 TA = 4,88 m, varsayım). Yön: kendi sahasının en iyi çektiği yönlerden biri.
- Sayı KPI'dan: her model hücresine gerçek hücrelerin ortalama bağlı kullanıcısı kadar. Gerçekte sahada ~11 hücre ve birkaç
  frekans var, modelde 3 hücre ve tek frekans; yani bu sayı bir katmanın kullanıcıları.
- Trafik: küçük paketler. Paket sıklığı, kesinti yokken her hücre KPI'daki kadar dolu olacak şekilde ayarlanır.
  Kesintide aynı kişiler aynı yerde kalır ve aynı veriyi ister.
- Şehirde saatler: 08:45, 15:30 (en çok kişi) ve 21:15 (hücreler en dolu).
- **Veriden mesafe düzeltmesi kaldırıldı** (danışmanın 24 Kasım kararı). Kuleye yakın yerlerde modelin fazla güçlü olması
  bilinen bir sınır olarak kabul edildi.

## 5. Araçlar

- **ns-3.44, klasik LTE/EPC modülü:** ana araç. Yüklü ns-3'e dokunulmaz; değişiklikler LTE kütüphanesinin özel kopyasında
  (`build_private_lte.py` kurar) ve senaryo dosyasında. Güncel düzen: `deneyler/42_sehir_modeli_ns3_2026-11-25/simulation/`.
  - `sindirgi_baseline.cc`: senaryo. Başlık dosyaları: `env-select-loss.h` (kullanıcının yerine göre UMa/RMa),
    `static-shadow-model.h` ve `spatial-field.h` (yumuşak gölgeleme), `building-vertical-model.h` (bina içi/araç kaybı),
    `handover-support.h` (araçlar), `uav-support.h` (İHA, 49 satır: ek eNB, 38 dBm, 0 dBi, Al-Hourani kaybı).
  - Her eklemeden sonra eski bir koşu tekrarlanıp sonuçların birebir aynı çıktığı kontrol edildi.
  - Sındırgı'da 1.473 kişiyle 4 s'lik bir koşu ~2,5 saat. Şehirde 6.200 kişi dizüstü bilgisayarda koşamadı (bellek).
- **Hızlı model (Python):** ns-3'ün hesabının sade hâli; çok durumu taramak için. Aynı kullanıcılarla ns-3 ile aynı sinyal gücü
  (fark 0,001 dB); kırsal kesinti ve İHA koşularında kişilerin %98'inden fazlasında aynı karar. **ns-3'ün yerine geçmez.**
  - Zincir: `40_sehir_modeli/model40.py` (yerleşim, kayıplar, anten) → `42/hazirla42.py` (yük kullanıcıları, yük ayarı)
    → `43_sehir_kesinti/hizli43.py` (yük çözümü `state`) → `48_iha_sehir/hizli48.py` (İHA) → `51/harita51.py` (servis haritası).
  - Kırsal: `44_sindirgi_duzeltmesiz/hizli44.py` → `47_iha_kirsal/hizli47.py`.
- **Servis haritası (Deney 51):** İHA'sız şebekenin hâlini bir kez hesaplayıp saklar; bir İHA yerleşimi sorulunca yalnız
  İHA'nın etkilediği kullanıcıları yeniden hesaplar. Tam hızlı model şehirde bir yerleşimi 8,5 s'de, harita ~0,02 s'de hesaplıyor.
  Tek basitleştirme: kullanıcılar İHA'ya geçince yer hücrelerinin boşalmasını saymaz.

## 6. Model gerçeğe ne kadar yakın

| Bölge | Ortanca sinyal gücü (model / gerçek) | Sahalarda güç farkı | Sahalarda kalite farkı | Normal günde servis yok |
|---|---|---|---|---|
| Balıkesir merkez (15:30) | −99,6 / −99,6 dBm | 7,3 dB | 3,0 dB | %4 |
| Sındırgı | −115,9 / −104,7 dBm | 9,9 dB | 6,4 dB | %25 |
| Edremit | −107,1 / −97,9 dBm | 11,0 dB | 4,0 dB | %11 |

- Kırsalda model ~10 dB zayıf; çoğu 3GPP'nin bina içi ve araç kaybından. Bu yüzden kırsal sonuçlar iki uçla verilir:
  kayıp açık (kötü taraf) ve kapalı (iyi taraf).
- **Gerçek kesintiyle sınama (Deney 50, saha 200, 27 Ekim 2025, 11:15–16:30):** komşulara geçen pay gerçekte %69–79,
  modelde %82. Hangi komşuya ne kadar gittiği de benzer (206 ve 204 en çok, sonra 224). Kesintisiz iki pazartesi arasında
  aynı hesap yalnız %2,4 sahte fark veriyor.

## 7. Kesintiler ve İHA'sız sonuçlar

- **Gerçek kesintiler (KPI'dan):** Sındırgı 482 (27–28 Ekim gecesi arıza, sonra bir hücre ~19 saat kapalı), Sındırgı 130
  (10 Ağustos, 30 dk, operatör kapatması), şehirde 195, 087+108, 116'nın iki yönü; Edremit 529 ve 105.
- **Kapasite yetiyor:** deprem anında bağlı kişi 1,6–1,85 kat artıyor ama kullanılan kapasite artmıyor (insanlar arıyor,
  mesajlaşıyor). Denenen tek sahalık hiçbir kesintide hücreler dolmuyor.
- **Sındırgı:** 482 kapanınca servissiz %2 → %20 (ns-3). 130 tek başına bir saha (en yakın komşu 9 km); kapanınca çoğu kişi kopuyor.
- **Yollar (ns-3, araçlar):** 130 kapanınca il yolunun 3,5–7 km'si daha servissiz; en uzun kopukluk 1,35 km.
- **Şehir:** tek saha kapanınca kullanıcılar 18–36 komşu hücreye dağılıyor; komşular rahatça kaldırıyor.
- **Şehirde büyük kesinti** (Deney 48, varsayım): gerçek şehir kesintileri çok küçük olduğu için SITE_000120'nin çevresindeki
  en yakın 4, 8 ve 16 ana saha kapatıldı. 16 saha kapalıyken kapanan sahaların kullanıcıları verinin %60'ını alıyor, %14'ü servissiz.

## 8. İHA modeli

- İHA = havada duran ek bir LTE hücresi. 38 dBm (3GPP TS 36.104, orta menzilli baz istasyonu), yönsüz anten 0 dBi (varsayım),
  yerdeki ağla **aynı frekans**, 20 MHz, 100 kaynak bloğu.
- Havadan yere kayıp: Al-Hourani vd. 2014. Şehir kullanıcısına "urban" (9,61 / 0,16 / 1 / 20 dB), kırsala "suburban"
  (4,88 / 0,43 / 0,1 / 21 dB). Görüş hattı olasılığı bakış açısına bağlı, kişi başına çekiliyor. Bina içi kaybı eklenir.
- Yükseklik 30–120 m (SHGM 400 ft sınırı). İHA sabit duruyor.
- Bağlanma ve kapasite yer hücreleriyle aynı kurallarla: en güçlü sinyale bağlan, SINR −6,7 dB altı servis yok, hücre dolunca
  kişi başına veri düşer.
- **Yer arama:** ızgara (kırsal 250 m, şehir 150 m) × 4 yükseklik. İHA'lar birer birer eklenir: kaba elemeyle en iyi 10 nokta
  seçilir, tam modelle sıralanır, en iyisi sabitlenir. Yeni İHA kazandırmazsa ya da 12'ye varınca durur. Sıralama: kapanan
  sahaların kullanıcılarında servissiz oranı, eşitse toplam veri. Yer, bütün çekilişlerin ortalamasına göre seçilir.
- **Modelde olmayanlar:** batarya, uçuş, kalkış yeri, rüzgâr, nöbetleşme, İHA'nın şebekeye bağlantısı (kusursuz sayılıyor).
  Sıradaki iş (ORCA köprüsü) bunları getirmek için.

## 9. İHA sonuçları

**Kırsal (Deney 47, deprem gecesi, 10 çekiliş):** kapanan sahanın kullanıcılarından servissiz kalanlar.

| Kesinti | İHA yok | 1 İHA | 2 İHA | 3 İHA |
|---|---|---|---|---|
| 482 | %20 | %12 | %8 | %5 |
| 130 | %77 | %50 | %41 | %32 |

- En iyi yükseklik 120 m. Saat fark etmiyor: kırsalda sorun sinyalin ulaşması.
- **ns-3 ile kontrol (3 çekiliş, 14 koşu):** 482'de %15 → 3 İHA %3,2 (hızlı model %18 / %4,8); 130'da %74 → %33
  (hızlı %77 / %36). Aynı kişiler İHA'ya bağlanıyor.

**Şehir (Deney 48, 3 çekiliş):**

| Saat | Kapanan saha | İHA yok: servissiz / veri | İHA ile |
|---|---|---|---|
| 15:30 | 8 | %2,5 / %77 | 3 İHA: %1,4 / %88 |
| 15:30 | 16 | %15 / %57 | 9 İHA: %4 / %80 |
| 21:15 | 8 | %3,9 / %90 | 4 İHA: %2,1 / %98 |
| 21:15 | 16 | %14 / %60 | 11 İHA: %4,5 / %90 |

- Şehirde sorun kapasite: bir İHA bir hücre kadar kapasite getiriyor. İHA'lar ayrı frekansta olsa 16 sahada servissiz üçte bir azalıyor.

**Kalabalık (Deney 49, kesinti yok, SITE_000269'un kullanıcıları ×1,5 / ×2 / ×3):** alınan veri ×2'de %74, 3 İHA aynı frekansta
%86, ayrı frekans + 9 dB yönlendirme (cell range expansion) ile %98. Aynı frekansta yönlendirme zarar veriyor.

**Yöntem karşılaştırması (Deney 50):**

| Yöntem | Ne biliyor | 482, 3 İHA servissiz | 130, 3 İHA servissiz | Şehir 16 saha, 11 İHA veri / servissiz |
|---|---|---|---|---|
| Rastgele | hiçbir şey | %18 | %54 | %65 / %12 |
| Sahanın üstü / en kalabalık sahaların üstü | saha konumu, KPI | %9 | %63 | %86 / %8 |
| Kopan kullanıcıları kümelemek (literatür) | kullanıcıların yeri | %6 | %39 | %77 / %7 |
| Yalnız operatör verisiyle arama | KPI, TA, anten yönü | %7 | %45 | %80 / %10 |
| Bizim arama | her şey | %5 | %32 | %90 / %4,5 |

- "Bizim arama" en iyi durumdur (her şeyi biliyor). Operatör verisiyle kırsal 482'de ~2 puan, şehirde (en kalabalık sahaların
  üstü) ~4 puan geride; dağınık 130'da 13 puan geride.

**Servis haritası (Deney 51):** 188 yerleşimde tam hızlı modelle karşılaştırıldı. Veride ortalama fark 0,2 puan (en çok 1,6),
servissizde 0,08 puan, sıralama uyumu 0,98–0,99, hız 0,02 s. Önceden yazılan bütün kabul sınırları tuttu.

## 10. Deney listesi (önemli olanlar)

Her deney `deneyler/NN_ad_tarih/` klasöründe; `KURALLAR.md` (önceden yazılan ayarlar) ve `SONUCLAR.md`.

| No | Konu |
|---|---|
| 01–19 | Sındırgı ağının ns-3'te kurulması, anten, SINR, yük, handover; ilk doğrulamalar |
| 20–28 | Kaynaklı parametreler, 3GPP anten deseni, yük ayarı, komşu saha kontrolü, stres testi (ses kapasitesi) |
| 29–34 | İhtiyaca göre zamanlayıcı, deprem kesintileri, hızlı model (31), kesinti ns-3 koşuları, yol hareketi |
| 35–39 | Bölge seçimi (Edremit), hep yayında payı, mantık denetimi, KPI gün içi trafik eğrileri |
| 40–43 | Şehir modeli (40), kesinti türleri (41), şehir ns-3 hazırlığı (42), şehir kesintileri (43) |
| 44–46 | Mesafe düzeltmesi kaldırılınca Sındırgı, yollar ve Edremit yeniden |
| 47 | İHA kırsal (482, 130) + ns-3 doğrulaması (3 çekiliş) |
| 48 | İHA şehir (4, 8, 16 saha kapalı) |
| 49 | Kalabalık, ayrı frekans, cell range expansion |
| 50 | Operatör verisiyle yer seçimi, literatür yöntemleriyle karşılaştırma, saha 200 ile gerçek kesinti sınaması |
| 51 | Şehir için hızlı servis haritası ve doğruluk kontrolü |

## 11. Bilinen sınırlar

- Bant ve güç bilinmiyor (tek frekans); anten yönleri ve eğim bilinmiyor; TA birimi varsayım; Experia SINR tanımı bilinmiyor.
- Experia ve KPI farklı yıllardan. Arazi düz.
- Kırsalda model ~10 dB zayıf; sonuçlar iki uçla.
- Yalnız indirme trafiği; saha çöktüğü an herkesin aynı anda yeniden bağlanması yok.
- İHA'da batarya, hareket, rüzgâr ve şebeke bağlantısı yok.
- Şehir ve kalabalık sonuçları yalnız hızlı modelden (şehir ns-3'ü dizüstünde koşmadı; sunucuda denenebilir).
- Şehirde büyük kesinti varsayım; yük yalnız seçili saatlerde hazır.

## 12. Sıradaki iş: ORCA ile zaman içinde İHA planlaması

- ORCA (`Mizyaz/multi_agent_planner`, İslam'ın projesi; sunucuda `~/multi_agent_planner`) çok ajanlı İHA planlamasını
  pekiştirmeli öğrenmeyle yapıyor. İHA'lar hareket ediyor; batarya, şarj ve yer istasyonuna (çok atlamalı) bağlantı var.
  - Ortam: `ReinforcementPlannerV2/Environment/sensing_env.py` (`MultiUAVSensingEnv`). Ödüller ayrı parçalar
    (`Environment/Reward/`, `@reward_term`). Eğitim: `ReinforcementPlannerV2/Training` (MAPPO, QMIX, PPO...).
  - Ayarlar: `uav400_config.py` (alan `area_xy_m`, hücre `cell_m`, hız `speed_mps`, adım `dt_s`, yükseklik),
    `config_tree.py` (`EnergyModelConfig`: `capacity_j`, `idle_cost_per_s`, `move_cost_per_m`; şarj istasyonları placeables'ta).
  - Ortamı kurmak için en az bir `obs_*` ayarı açık olmalı (ör. `obs_position=True`).
  - Linux'a göre yazılmış (dosya kilidi `fcntl`); sunucuda sorun yok.
- **Plan:** bizim depoda bir köprü dosyası. ORCA'nın ortamını dışarıdan kullanır, ödülü Deney 51'in servis haritası verir.
  ORCA'nın deposu değiştirilmez.
- **Önce ayarlar kullanıcıya sunulup onaylanacak:** şehir alanı ~6 km × 6 km, ızgara 150 m (haritayla aynı), İHA hızı (ör. 10–15 m/s),
  karar aralığı, batarya ~30–40 dk uçuşa göre, şarj/kalkış yerleri = çalışan sahalar, İHA sayısı, kesintinin 4 → 8 → 16 sahaya
  hangi anlarda büyüdüğü, yük (şimdilik 21:15 sabit).
- Dikkat: ORCA'nın varsayılanları küçük bir görev için (400 m, 2,5 m/s, 20 s); batarya modeli sabit sayılarla çalışıyor.
  ORCA'da İHA bir algılayıcı/aktarıcı; kullanıcıya servis kısmı bizim haritadan gelir.
- Sonra: bulunan plan 15 dakikalık dilimlere bölünüp her dilim tam hızlı modelle, mümkünse ns-3 ile denenir.
