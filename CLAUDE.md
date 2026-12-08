# Turkcell LTE + İHA projesi: çalışma kuralları

Önce `DEVAM_NOTU.md` (kısa durum), sonra `PROJE_REHBERI.md` (projenin geniş anlatımı). Sunucuda kurulum: `SUNUCU_KURULUM.md`. Denenip bırakılanlar `DENENENLER.md`'de.

## İletişim
- Kullanıcıyla sade, gündelik Türkçe konuş. Uydurma etiketler kullanma; terimi düz kelimelerle ve örnekle anlat.
- "Nerede kaldık / ne yapmalıyız / plan" sorusuna önce hedefe bağlı kısa bir plan ver ve onay bekle. Aynı turda koşu başlatma.
- Bir alt soruya cevap, bütün planın onayı değildir. "Başla" denmeden kod ya da koşuya geçme.
- Kullanıcı istemedikçe danışmana mesaj ya da taslak hazırlama.
- Kullanıcı "ben yokken" derse soru bırakma: makul olanı seç, kararı ve nedenini KURALLAR/SONUCLAR'a yaz, devam et.

## Deney düzeni
- Her deney `deneyler/NN_ad_tarih/` klasöründe. Ayarlar `KURALLAR.md`'ye **sonuçlar görülmeden** yazılır. Sonradan eklenen bir şey varsa ne zaman ve neden eklendiği açıkça yazılır.
- Yeni bir durumda her ayarı tek tek sorgula (eskiden kalma ayarı ezbere taşıma) ve koşudan önce kullanıcıyla anlaş.
- Uzun koşudan önce eski deneylerde yazılı sınırları oku ve kısa bir deneme koşusu yap.
- Belgeler yalnız bugünkü hâli gösterir; denenip bırakılan yollar `DENENENLER.md`'ye bir satır olarak eklenir.
- Küçük adımlarla çalış, her adımı kaydet. Kullanıcı bilgisayarı her an kapatabilir.

## Model
- ns-3 projenin ana aracı. Hızlı model yalnız tarama içindir; onu ns-3'ün yerine geçiyormuş gibi sunma. Başlıca sonuçlar mümkünse ns-3'ten.
- Yüklü ns-3'ün dosyalarına dokunma; değişiklikler özel LTE kopyasında ve senaryo dosyalarında.
- Veride olmayan bilgiyi (bantlar, anten yönleri, Experia tanımları) Turkcell'den istemeyi **asla önerme**; bunlar kalıcı sınırlar. Açık kaynak, standart ya da önceden yazılmış varsayımla kapat.

## Veri ve güvenlik
- Operatör verisi (ham Excel'ler, `*.csv.gz`, Deney 48 `cache/`) GitHub'a ya da herkese açık hiçbir yere gitmez.
- CellMapper'dan toplu veri çekme.
- Commit ve push yalnız kullanıcı isteyince. `ana_proje/main_yerel_yedek_*.tex` commit edilmez.
- ORCA (`~/multi_agent_planner`, İslam'ın projesi): yalnız oku ve dışarıdan kullan. Ona commit ya da push yapma.
