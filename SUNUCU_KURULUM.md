# Sunucu kurulumu: sunucudaki ajan için yapılacaklar

8 Aralık 2026. Okul sunucusu (Ubuntu 24.04, 64 çekirdek, 251 GB bellek, kullanıcı `kepler`, paylaşılan; sudo yalnız kullanıcıda).
Önce `CLAUDE.md`, `DEVAM_NOTU.md` ve `PROJE_REHBERI.md`'yi oku. Sonra bu listeyi sırayla yürüt. Her adımın sonunda kontrolü
yap; tutmazsa dur ve kullanıcıya sade Türkçeyle söyle. sudo, `apt` ya da büyük indirme gerekirse önce kullanıcıya sor.

## 0. Şu anki durumu öğren

Kullanıcı bazı adımları elle yapmaya başladı; neyin bittiği belli değil. Önce bak:

```bash
ls ~/multi_agent_planner ~/Turkcell ~/ana_proje_lab 2>&1 | head
conda env list
```

- `~/multi_agent_planner`: ORCA. Kurulu, `planner` conda ortamı çalışıyor (`environment.yml` + `pip install -r requirements.txt`).
  **Değiştirme, commit ya da push yapma.**
- `~/Turkcell`: bizim proje. Yoksa `git clone https://github.com/buseinc/Turkcell.git ~/Turkcell` (token kullanıcı girer).
  Varsa `git pull`.
- `~/ana_proje_lab`: laboratuvar bilgisayarından gelen ham veri. Yoksa 1. adım.

## 1. Ham veri (yalnız kullanıcı yapabilir)

Ham veri laboratuvar bilgisayarında, `C:\Users\bi025305\Downloads\paylasim\Turkcell\ana_proje`. Sunucu oraya ulaşamaz.
`~/ana_proje_lab` yoksa kullanıcıdan laboratuvar bilgisayarının PowerShell'inde şunu çalıştırmasını iste:

```powershell
scp -r "C:\Users\bi025305\Downloads\paylasim\Turkcell\ana_proje" kepler@10.100.14.10:~/ana_proje_lab
```

(Kullanıcının dizüstünde bütün operatör verisinin hazır paketi de var: `C:\Users\20umu\turkcell_veri_2026-12-07.tar.gz`,
50 dosya, türetilenler dahil. Dizüstü okul ağına bağlanırsa bu paket gönderilip `tar -xzf ... -C ~/Turkcell` ile açılabilir;
o zaman 3. adıma gerek kalmaz.)

## 2. Ham veriyi projeye yerleştir ve kontrol et

```bash
mv ~/ana_proje_lab/"LTE Main KPI_"* ~/Turkcell/ana_proje/
mkdir -p ~/Turkcell/ana_proje/experia
mv ~/ana_proje_lab/experia/experia.xlsx ~/Turkcell/ana_proje/experia/
chmod 700 ~/Turkcell
ls -d ~/Turkcell/ana_proje/"LTE Main KPI_"*
sha256sum ~/Turkcell/ana_proje/experia/experia.xlsx "$(ls -d ~/Turkcell/ana_proje/'LTE Main KPI_20251028'*)"/*.xlsx | cut -c1-16
```

- 10 KPI klasörü olmalı: 0803, 0809, 0810, 0811, 0817, 1020, 1026, 1027, 1028, 1103. Eksik varsa kullanıcıya söyle.
- `experia.xlsx` → `884843ed3786c970`, 1028 KPI dosyası → `38cd55ac9f849b80`. Farklıysa dur: başka bir sürüm demektir.
- `~/ana_proje_lab`'da başka işe yarar veri yoksa sil (`rm -rf ~/ana_proje_lab`). Silmeden önce içine bak.
- `git status` temiz kalmalı (ham veri `.gitignore`'da). Ham veri **asla** commit edilmez.

## 3. Türetilen dosyaları yeniden üret

Bunlar ham veriden betiklerle üretiliyor (listesi `DEVAM_NOTU.md` bölüm 4'te). Her betiğin başındaki açıklamayı oku,
gereken sırayı oradan çıkar. Kabaca sıra:

1. Deney 35 `secim.py`, Deney 39 `suz.py` ve `trend.py` (yuk_saatleri_*), Deney 41 `suz41.py`.
2. Deney 40 `hazirla40.py` (experia_40), sonra `model40.py` (users_ana_model).
3. Deney 44 `hizli44.py` (users44).
4. Eski deneyler (09, 13, 14, 27) yalnız o deneylere dönülürse gerekir; şimdilik atlanabilir.

**Kontroller:**
- `deneyler/42_sehir_modeli_ns3_2026-11-25/hazirla42.py`, Deney 40'ın kullanıcılarını yeniden üretip kaydedilenle karşılaştırır
  ("reproduction max |RSRP diff|" ≤ 0,011 dB olmalı).
- Deney 48 önbelleği eksikse kendiliğinden kurulur. 21:15'in üç çekilişini kur ve Deney 51'in kısa denemesini tekrarla:
  16 saha, Deney 48'in 11 İHA'lık yerleşimi, çekiliş 42 → harita / tam model: hedefin aldığı veri ~0,873 / ~0,885.
  Kod örneği: `deneyler/51_sehir_servis_haritasi_2026-12-07/kontrol51.py` (`placements`, `H.freeze`, `H.score`, `h48.evaluate`).
- Sayılar `SONUCLAR.md`'lerdekinden farklı çıkarsa dur ve kullanıcıya söyle; üzerine yazma.

Bizim kodun paketleri `planner` ortamında çoğunlukla var. Eksikse: `pip install scikit-learn openpyxl`.
Kod Windows'ta yazıldı; yollar `Path` ile kuruldu. Linux'ta takılan bir yer çıkarsa düzelt ve commit mesajında yaz.

## 4. ns-3.44 (isteğe bağlı; şehir ns-3 koşuları için)

- Dizüstünde şehir ns-3'ü bellek yetmediği için koşmadı (Deney 43). Sunucuda 251 GB var; asıl kazanç bu olabilir.
- Kurulum: ns-3.44'ü ev klasörüne kur (`~/ns-allinone-3.44/ns-3.44` ya da `NS3_ROOT` ile ver; bkz. `simulation/ns3_paths.py`).
  Derleme araçları için `apt` gerekebilir: önce kullanıcıya sor.
- Sonra `deneyler/42_sehir_modeli_ns3_2026-11-25/simulation/build_private_lte.py` ile özel LTE kopyası. Yüklü ns-3'ün dosyalarına dokunma.
- Kontrol: kayıtlı bir kırsal koşuyu tekrarla (ör. `results/N47_K1_0`) ve `result.json`'daki sayılarla karşılaştır.
- Şehir ns-3 koşusu yeni bir deney: önce ayarlar `KURALLAR.md`'ye yazılıp kullanıcıyla anlaşılır.

## 5. Sonra: ORCA köprüsü

Ayrıntı `PROJE_REHBERI.md` bölüm 12'de. Kod yazmadan önce ayarları (alan, ızgara, hız, karar aralığı, batarya, şarj/kalkış yerleri,
İHA sayısı, kesintinin zamanlaması) yeni bir deney klasöründe `KURALLAR.md`'ye yaz, kullanıcıya sade Türkçeyle sun ve "başla" bekle.
