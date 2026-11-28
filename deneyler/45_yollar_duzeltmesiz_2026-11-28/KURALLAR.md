# Deney 45: Yollarda hareket, düzeltmesiz, kurallar (28 Kasım)

Kullanıcıyla 28 Kasım'da kararlaştırıldı. Sonuçlar görülmeden yazıldı.

## Amaç

Deney 34'ü (Sındırgı yolları, 130 ve 482 çökünce araçlar) mesafe düzeltmesi olmadan, deney 44'ün modeliyle yeniden yapmak.

## Değişmeyenler (deney 34'ten)

- Yollar: OpenStreetMap ana yolları (zaten indirilmiş, `34_yol_hareketi/inputs`). Ana sahaların 6 km çevresindeki 301 km.
- Rotalar: A = 130'un yanındaki il yolu (16,7 km), B = 482'nin yanındaki D240 (10,9 km).
- Araçlar: 90 km/s, rota 1 km'lik parçalara bölünmüş, her parçada her yöne bir araç (A'da 34, B'de 22). Araç sayısı bir test ayarı, gerçek trafik değil.
- Hücre geçişi: X2 + A3 (3 dB, 256 ms), deney 34'teki gibi.
- Ölçüt: servis yok = sinyal kalitesi < −6,7 dB; yolda servissiz kilometre, en uzun kopukluk, bağlantısı kopan araç.

## Değişenler

| Ayar | Deney 34 | Öneri | Neden |
|---|---|---|---|
| Mesafe düzeltmesi | vardı | yok | hocanın kararı |
| Model | deney 29 (RMa, 30 m) | deney 44 (RMa, 35 m, %4,8 sürekli yayın, gölgeleme 4/8 dB) | düzeltmesiz Sındırgı modeli |
| Araçtaki kayıp | yoktu | **her araç arabanın içinde: N(9, 5) dB** | TR 38.901 7.4.3.2; araçtaki telefon için standart kayıp |
| Yan hâl | — | araç kaybı yok | deney 44'teki iki hâl gibi (kötümser / iyimser uç) |
| Gölgeleme ve görüş hattının değişme mesafesi | 120 m / 60 m | **120 m / 60 m** | TR 38.901 kırsal değerleri (Tablo 7.5-6 ve 7.6.3.1-2). Aşağıdaki nota bakın |
| Arka plan yükü | her hücrede bir yük kullanıcısı, doluluk deney 33'ün ns-3 değeri | aynı yöntem; hedef doluluk deney 44'ün ns-3 kesintisiz koşusundan | 1.473 sabit kullanıcıyı 40 s boyunca koşmak günler sürer |

**Not (deney 44):** Deney 44'te şehir modelinden 50 m / 50 m'yi aynen taşımışım. Kırsal için standart değer 120 m / 60 m. Bu, saha ortalamalarını ve servis yok paylarını büyük ölçüde değiştirmez (dalgalanmanın büyüklüğü aynı, yalnız ne kadar uzakta değiştiği farklı), ama yollarda araç sinyalinin ne sıklıkla sıçradığını belirler. Yollar için standart değer kullanılmalı. Deney 44'ün hızlı model hesabı 120/60 ile birkaç dakikada tekrarlanabilir.

## Sıra

1. Hızlı model: yol boyunca 50 m'de bir nokta, K0–K3, 10 anten çekilişi, iki hâl.
2. ns-3: rota A kesintisiz ve 130 kapalı, rota B kesintisiz ve 482 kapalı; ana hâl, çekiliş 42; ~41 s. Deney 34'te dördü paralel 1,5 saat sürdü.
