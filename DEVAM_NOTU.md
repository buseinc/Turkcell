# Devam notu: projeyi başka bir bilgisayarda ya da başka bir yapay zekâyla sürdürmek için

Son güncelleme: 7 Aralık 2026. Projeye hiç bakmamış biri (insan ya da yapay zekâ) kaldığımız yerden devam edebilsin
diye yazıldı. Çalışma kuralları `CLAUDE.md`, geniş anlatım `PROJE_REHBERI.md`, sunucu kurulumu `SUNUCU_KURULUM.md`. Denenip bırakılan yollar `DENENENLER.md`'de.

## 1. Proje ne

- Turkcell'in Balıkesir bölgesindeki LTE şebekesinin, operatör verisinden (saha yerleri, KPI, Experia, TA) beslenen
  **temsili** bir kopyası. Birebir kopya iddiası yok.
- Ana araç **ns-3.44** (klasik LTE/EPC modülü). Yanında bir **hızlı model** var: ns-3'ün formüllerinin Python'daki sade hâli,
  çok durumu taramak için. Önemli sonuçlar ns-3 ile kontrol edilir.
- Amaç: kesinti ve kalabalıkta şebekenin ne olduğunu göstermek ve İHA (dron baz istasyonu) desteğini incelemek.
  Hedef bir IEEE konferans makalesi.
- Danışman: Evşen Yanmaz Adam. Taslak `ana_proje/main2.tex` (Türkçe, bugünkü hâl). İHA bölümü
  `\subsection*{İHA ile destek}` başlığında.
- Bölgeler: **Sındırgı** (kırsal, 24 saha; deprem gecesi 27–28 Ekim 2025) ve **Balıkesir merkez** (şehir, 94 saha).

## 2. Nerede kaldık (7 Aralık)

**Bitti:**
- Şebeke modeli (Sındırgı ve şehir), ns-3 ve hızlı model. Kırsalda iki model kişilerin %98'inden fazlasında aynı kararı veriyor.
- Gerçek kesintiyle sınama (Deney 50, saha 200, 27 Ekim): komşulara geçen pay gerçekte %69–79, modelde %82.
- İHA desteği (hızlı model):
  - Kırsal (gerçek kesintiler 482 ve 130), Deney 47: 3 İHA ile servissiz 482'de %20 → %5, 130'da %77 → %32.
    ns-3 ile 3 çekilişte kontrol edildi: 482'de %15 → %3,2, 130'da %74 → %33.
  - Şehir (biz kapattık: SITE_000120 çevresindeki 4, 8, 16 saha), Deney 48: 16 saha kapalıyken 11 İHA ile alınan veri %60 → %90.
  - Kalabalık (Deney 49): kullanıcı ×2–×3 olunca aynı frekansta İHA yetmiyor; ayrı frekansta çok daha iyi.
  - Yöntem karşılaştırması (Deney 50): tam bilgiyle arama en iyisi; yalnız operatör verisiyle kırsal 482'de ~2 puan,
    şehirde ~4 puan geride; dağınık 130'da 13 puan geride.
- **Deney 51:** şehir için hızlı **servis haritası**. Tam hızlı modelden ortalama 0,2 puan (en çok 1,6) farklı, ~400 kat
  hızlı (bir yerleşim ~0,02 s). Bütün kabul sınırları tuttu.

**Sıradaki iş: İHA'ların zaman içinde planlanması, ORCA'nın RL koduyla.**
- Bizim İHA modeli gerçekçi değil: İHA sabit duruyor; batarya, uçuş, kalkış yeri ve İHA'nın şebekeye bağlantısı yok.
- ORCA (`github.com/Mizyaz/multi_agent_planner`, İslam'ın projesi) çok ajanlı İHA planlamasını RL ile yapıyor:
  hareket, batarya ve şarj, yer istasyonuna bağlantı (çok atlamalı) var.
- **Plan:** ORCA'nın ortamını (`ReinforcementPlannerV2/Environment/sensing_env.py`, `MultiUAVSensingEnv`) ve eğitim
  kodunu (`ReinforcementPlannerV2/Training`) **bizim depoda yazılacak bir köprü dosyasıyla** kullanmak. Ödülü Deney 51'in
  servis haritası verir (kapanan sahaların kullanıcılarının aldığı veri).
- **ORCA'nın deposu değiştirilmez, ona commit ya da push yapılmaz.** Yalnız okunur ve dışarıdan kullanılır.
- Önce ayarlar yazılıp kullanıcıya sunulacak (alan ~6 km × 6 km, ızgara 150 m, İHA hızı, batarya süresi ~30–40 dk, şarj
  ve kalkış yerleri = çalışan sahalar, İHA sayısı, kesintinin 4 → 8 → 16 sahaya hangi anlarda büyüdüğü). Onaydan sonra deneme eğitimi.
- Dikkat: ORCA'nın varsayılanları küçük bir görev için (400 m alan, 2,5 m/s, 20 s adım); batarya modeli sabit sayılarla,
  gerçek uçuş süresine göre ayarlanmalı. ORCA'da İHA bir algılayıcı ya da aktarıcı; kullanıcıya servis kısmı bizim haritadan gelir.
- Sonra: ORCA'nın bulduğu plan 15 dakikalık dilimlere bölünüp her dilim tam hızlı modelle, mümkünse ns-3 ile denenir.

**Açık kalanlar:**
- Şehirde ns-3: dizüstü bilgisayarda bellek yetmedi (Deney 43). Okul sunucusunda (251 GB) denenebilir.
- Yük şimdilik 21:15'te sabit; başka saatler hazır değil (her saat ve çekiliş için kurulum ~10–35 dk).

## 3. Klasörler

- `ana_proje/`: taslak (`main2.tex` güncel), ham veri (yerelde), ns-3 senaryosunun ilk hâli.
- `deneyler/NN_ad_tarih/`: her deney ayrı klasör. Her birinde `KURALLAR.md` (sonuçtan önce yazılan ayarlar),
  `SONUCLAR.md`, kod ve sonuç JSON'ları.
- Güncel ns-3 düzeni: `deneyler/42_sehir_modeli_ns3_2026-11-25/simulation/` (`sindirgi_baseline.cc`, eklenen başlık
  dosyaları, `uav-support.h`, `build_private_lte.py`, `ns3_paths.py`). Yüklü ns-3'e dokunulmaz; LTE kütüphanesinin özel
  kopyası `build_private_lte.py` ile kurulur. ns-3 yolu `NS3_ROOT` ile verilir.
- Hızlı model zinciri: Deney 40 (şehir modeli, `model40.py`) → 42 (`hazirla42.py`) → 43 (`hizli43.py`, yük çözümü)
  → 48 (`hizli48.py`, İHA) → 51 (`harita51.py`, servis haritası). Kırsal: 44 (`h43`-tabanlı Sındırgı) → 47.

## 4. Operatör verisi

- Ham KPI/Experia Excel'leri ve onlardan üretilen `*.csv.gz` dosyaları ile Deney 48 önbelleği (`cache/*.pkl`) **operatör
  verisi**. `.gitignore`'da; **GitHub'a ya da herkese açık hiçbir yere konmaz.**
- Depodan indirilen kopyada bu dosyalar yok. Sunucuda yalnız kullanıcının okuyabileceği izinlerle durur (`chmod 700`).
- Ham veri: `ana_proje/LTE Main KPI_*/*.xlsx` (10 gün: 0803, 0809, 0810, 0811, 0817, 1020, 1026, 1027, 1028, 1103) ve
  `ana_proje/experia/experia.xlsx`. Bunlar elle kopyalanır. Doğruluk kontrolü: `experia.xlsx` SHA-256 `884843ed3786c970…`
  (54.354.782 bayt), 1028 KPI dosyası `38cd55ac9f849b80…` (69.299.353 bayt).
- Türetilen dosyalar ham veriden yeniden üretilir (her betiğin başındaki açıklamaya bak):
  `35_bolge_secimi/secim.py` (experia_cells*, kpi_cells*), `39_trafik_trendleri/suz.py` (kpi_*.csv.gz; yuk_saatleri_* aynı klasördeki
  betiklerden), `40_sehir_modeli/hazirla40.py` (experia_40) ve `model40.py` (users_ana_model), `41_kesinti_turu/suz41.py` (kpi41),
  `44_sindirgi_duzeltmesiz/hizli44.py` (users44), `27_komsu_saha_kontrolu/prepare.py`, Deney 09/13/14'ün hazırlık betikleri.
  Deney 48 önbelleği (`cache/*.pkl`) `hizli48.prepared` ile eksikse kendiliğinden kurulur (çekiliş başına ~10–35 dk).
  `hazirla42.py` Deney 40'ın kullanıcılarını yeniden üretip kaydedilenle karşılaştırır; üretimin aynı çıktığı böyle kontrol edilir.

## 5. Ortamlar

- **Okul sunucusu (7 Aralık'tan itibaren ana çalışma yeri):** Ubuntu 24.04, 64 çekirdek, 251 GB bellek, kullanıcı `kepler`.
  ORCA `~/multi_agent_planner`'da, conda ortamı `planner` (`environment.yml` + `pip install -r requirements.txt`).
  ORCA'nın ortamı orada çalışıyor (adım ~0,002 s). Paylaşılan sunucu; sudo yalnız kullanıcıda.
- Dizüstü bilgisayar (Windows, kullanıcı 20umu): Python 3.12, ns-3.44 WSL'de `/home/umut/ns-allinone-3.44/ns-3.44`.
- Bizim hızlı model numpy/pandas/scipy/scikit-learn/matplotlib istiyor. Windows'ta yazıldı; yollar `Path` ile, Linux'ta da çalışması beklenir.
