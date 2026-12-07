# Deney 51: Şehir için hızlı servis haritası ve doğruluk kontrolü

7 Aralık. Sonuçlar görülmeden yazıldı. Hızlı model.

## Amaç

Zaman içinde İHA planlamak (kesinti büyürken İHA'ları yerleştirmek, değiştirmek) için her adımda
"İHA'lar şu noktalarda ve yüksekliklerdeyken kim servis alır, ne kadar veri gelir?" diye soracak.
Tam hızlı model şehirde bir yerleşimi **8,5 saniyede** değerlendiriyor (4.739 nokta, 282 hücre; yük çözümü 80 adıma kadar).
Milyonlarca adım için bu çok yavaş. Bu yüzden hızlı bir **servis haritası** kurulur ve kullanılmadan önce tam hızlı
modelle karşılaştırılır. Tutmazsa kullanılmaz.

## Senaryo

- Deney 48'in şehir modeli ve kesintisi olduğu gibi: merkez SITE_000120, kapanan sahalar merkeze en yakın 4, 8, 16 ana saha.
- Zaman çizelgesi: kesinti 4 → 8 → 16 sahaya büyür. **Kesinti varsayımdır**; yük gerçek KPI'dan.
- Yük: 21:15 (veri zirvesi), 3 çekiliş (42, 7, 99). Başka saatler modelde hazır değil (her saat ve çekiliş için kurulum ~35 dk);
  bu deneyde çizelge boyunca yük 21:15'te sabit. Saat saat yük sonraki adım.
- Aday noktalar: 16 sahalık kesintinin ızgarası (merkezden en uzak kapanan saha + 2 km, 150 m aralık, 1.180 nokta),
  yükseklikler 30 / 60 / 90 / 120 m. Üç aşamada da aynı ızgara.
- İHA ayarları Deney 48 ile aynı (38 dBm, 0 dBi, aynı frekans, Al-Hourani şehir/banliyö).

## Servis haritası (ne saklanır, nasıl hesaplanır)

Her çekiliş için bir kez:
- Her kullanıcının her aday noktadan ve yükseklikten alacağı İHA sinyali (Deney 48'deki `uav_rsrp`, görüş hattı çekilişi dahil).
- Her kesinti aşaması için yer şebekesinin İHA'sız hâli: kullanıcının bağlı olduğu hücre, kendi sinyali, yer hücrelerinden
  gelen girişim (hücre doluluklarıyla, 100 kaynak bloğu örneğiyle, tam modeldeki gibi), trafik.

Bir İHA yerleşimi sorulduğunda:
- Kullanıcı en güçlü sinyale bağlanır (yer hücresi ya da İHA).
- İHA'ların girişimi herkese eklenir. İHA dolulukları birkaç adımda çözülür.
- **Tek basitleştirme:** yer hücrelerinin doluluğu İHA'sız hâlde sabit tutulur (kullanıcı İHA'ya geçince yer hücresinin
  boşalması girişimi azaltmaz). Veri payı (hücre dolunca kişi başına düşen) yine yeniden hesaplanır.
- Çıktılar tam modelle aynı ölçüler: hedef kullanıcıların aldığı veri, hedefte servissiz oranı, herkesin aldığı veri.
  Hedef kullanıcı = normal günde kapanan sahalardan servis alanlar (Deney 48 tanımı).

## Doğruluk kontrolü

- **Yerleşimler** (her aşama K4, K8, K16; 21:15; 3 çekiliş):
  - İHA sayısı 1, 2, 3, 4, 6, 8, 11; her sayıda 8 rastgele yerleşim (ızgaradan rastgele nokta, rastgele yükseklik);
  - Deney 48'in bulduğu en iyi yerleşimler (1'den o aşamanın İHA sayısına kadar).
  - Ek: 15:30, K16, aynı kural, yalnız 3 ve 11 İHA (saat değişince haritanın davranışı).
- Her yerleşim hem haritayla hem tam hızlı modelle değerlendirilir; 3 çekilişin ortalaması karşılaştırılır.

**Kabul sınırları:**

| Ölçü | Sınır |
|---|---|
| Hedefin aldığı veri, ortalama mutlak fark | ≤ 2 puan, en büyük fark ≤ 5 puan |
| Hedefte servissiz oranı, ortalama mutlak fark | ≤ 1 puan |
| Sıralama uyumu (Spearman, hedefin aldığı veri), aynı aşama ve aynı İHA sayısındaki yerleşimler arasında | ortanca ≥ 0,90 |
| Sıralama uyumu, bütün yerleşimler | ≥ 0,95 |
| Hız | bir yerleşim, bir çekiliş ≤ 0,05 s |

- **Ek (kısa denemeden sonra, tam kontrolden önce eklendi):** 4 sahalık kesintide hedef kullanıcılar İHA'sız da verinin ~%98'ini
  alıyor; yerleşimler arasında fark yok denecek kadar az. Sıralama uyumu yalnız tam modelde yerleşimler arası farkın en az
  1 puan olduğu gruplarda hesaplanır (yoksa sıralama anlamsız gürültüdür). Farklar ve hız bütün gruplarda bakılır.
- Kısa denemede (7 yerleşim, çekiliş 42) fark en çok 1,2 puan; hız ilk sürümde 0,17 s idi, İHA'nın dokunmadığı kullanıcılar
  yeniden hesaplanmayınca 0,03–0,07 s oldu (sonuç değişmedi).

**Tutmazsa (önceden belirlenen düzeltme):** yer hücrelerinin doluluğu bir kez yeniden hesaplanır (kullanıcılar İHA'ya geçtikten
sonra), sonra girişim güncellenir. Kontrol aynı yerleşimlerle tekrarlanır. Yine tutmazsa harita kullanılmaz; nedeni yazılır.

## ns-3 hakkında

- Haritayla bulunan zamanlı bir İHA planı sonra 15 dakikalık dilimlere bölünüp her dilim sabit İHA yerleriyle denenebilir.
- **Sınır:** şehirde tam kullanıcı sayısıyla ns-3 bu bilgisayarda koşamadı (Deney 43: bağlanma 2,5 saat, bellek yetmedi).
  Şehir için ns-3 ancak küçültülmüş bir bölgeyle (örneğin kesinti alanı ve yakın çevresi) mümkün. Ayrıca kararlaştırılacak.

## Bilinen sınırlar

- Yük çizelge boyunca tek saatte sabit (21:15).
- Kesintinin büyümesi ve zamanlaması varsayım.
- Harita ızgara noktalarında; ızgaralar arası (150 m) değer yok.
- Batarya, kalkış, uçuş, nöbetleşme, İHA'nın şebeke bağlantısı bu deneyde yok.
