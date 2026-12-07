# Deney 49: Kesinti yokken kalabalık ve İHA

5 Aralık. Hızlı model. Sonuçlar görülmeden önce yazıldı, ayarlar kullanıcıyla kararlaştırıldı. Kod `hizli49.py`.

## Soru

Kesinti olmadan, bir yerde trafik normalin üstüne çıkarsa (maç, fuar, bayram gibi) kullanıcılar ne kadar veri kaybeder,
İHA'lar bunun ne kadarını geri getirir?

## Neden bu yer

Gerçek KPI'da (3 pazartesi, 21:15) şehir modelindeki en dolu saha SITE_000269. 22 hücresinin 13'ü %70'in üstünde,
en dolu hücresi %94. Normal akşam dolmaya yakın ama dolmuyor. Merkezin 4,3 km güneyinde ve yalnız: en yakın saha 1,2 km uzakta.
Bu yüzden fazla trafiği komşu sahaların alması zor.

## Ayarlar

- Taban model: Deney 48 ile aynı (Deney 43 şehir modeli), 21:15, 3 anten çekilişi (42, 7, 99). Hazır olan model kullanılıyor.
- Kalabalık bölgesi: normal akşam SITE_000269'dan servis alan kullanıcılar (modelde yaklaşık 110 kişi).
- Kalabalık adımları: bu kişilerin sayısı ×1,5, ×2, ×3. Yeni kişiler var olanların yanına konuyor (aynı yerde ikinci bir kişi).
  Her kişi normal akşamki kadar veri istiyor. Artış miktarı bizim varsayımımız; başlangıç gerçek veri.
- Ölçü: bölgedeki kişilerin istediği verinin ne kadarını aldığı ve servissiz kalanlar. Şehrin geri kalanı da ayrıca izleniyor.
- İHA: Deney 48 ile aynı. 38 dBm, yönsüz anten, aynı frekans, 30/60/90/120 m, Al-Hourani modeli.
  269 çevresinde ±2 km'lik ızgara (150 m aralık), her İHA için en iyi 10 aday ve 4 yükseklik denenir.
  Yeni İHA kazanç getirmeyince durulur (en çok 12 İHA).
- Yan soru: aynı İHA'lar ayrı frekansta olsa (Deney 48'deki gibi).
- Yan kontrol, hücre menzili genişletme (3GPP Rel-10 eICIC'teki "cell range expansion"): kısa denemede bir İHA yalnızca
  20–35 kişi aldı, çünkü kullanıcı en güçlü sinyale bağlanıyor ve sahanın kendi anteni çok daha güçlü.
  Aynı İHA yerleriyle, bağlanma kararında İHA'ya 6 dB ve 9 dB avantaj verilir. Sinyal kalitesi gerçek sinyalden hesaplanır.
  Kod `cre49.py`. Yerler avantajsız aramadan geldiği için sonuç temkinli.

## Bilinen sınırlar

- Kalabalık yalnızca 269'un kullanıcılarında artıyor; gerçekte kalabalık komşu sahalara da taşabilir.
- Modelde sahada 3 hücre ve tek frekans var; gerçekte 269'da 22 hücre (birkaç bant). Toplam yük KPI'ya ayarlı.
