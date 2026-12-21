# Mavi Eşik

Şarkının hikâyesi evde kalan iki fincandan, tek başına içilen bir sabah çayına uzanıyor. Nakaratta tekrarlanan “Bir adım, bir adım”ı klipte yürüyüş hareketine çevirdik. Petrol mavisi, turkuaz ve kehribar tonları şarkının kapağından geliyor.

## Dinlemek ve izlemek

Aşağıdaki medya dosyaları masaüstü arşivindedir. GitHub kopyasında zamanlamalar, görseller ve kod bulunur.

| İstediğiniz sürüm | Bu klasöre göre dosya |
| --- | --- |
| Kodla üretilen ilk demo | `demo/Mavi Esik.wav` |
| Tam altyapı ve heceli vokal provası | `Mavi Esik - Altyapi.wav` ve `Mavi Esik - Vokal Rehberi.wav` |
| vidIQ’nun vokal ve eşliği birlikte ürettiği yorum | `Mavi Esik - vidIQ.mp3` |
| Tam vokalli klip | `Mavi Esik - Vokalli Klip.mp4` |
| Prova altyapısıyla yatay klip | `Mavi Esik - Ritimli Klip.mp4` |
| Kapaklı 30 saniyelik dikey yayın | `2D Shorts/Mavi Esik - Kapakli Shorts.mp4` |
| Hareketli dikey klip ve kapak | `2D Shorts/Mavi Esik - Hareketli 2D Shorts.mp4` · [Dikey JPG](2D%20Shorts/Mavi%20Esik%20-%20Dikey%20Shorts%20Kapagi.jpg) |

## Besteyi ve sözleri değiştirmek

[Tam şarkının kodunda](mavi_esik_tam.py) `PULSE` ana vuruşu, `FORM` bölüm sırasını, `CHORUS` nakaratı tanımlar. Beste 96 ana vuruş/dakika ve 12/8 ölçüdedir. `Phrase` içindeki kısa çizgiler heceleri, `onsets` girişlerini, `pitches` notaları ve `release` sesi bırakma anını verir. Örneğin “Bir a-dım” üç hece olduğu için üç giriş ve üç nota ister. Son heceden sonra boşluk bırakarak nefes alanını koruyun. [Söz ve nefes rehberini açın.](Mavi%20Esik%20-%20Sozler.txt)

Proje kökünden çalıştırın. Beste betiği iki prova WAV’ını ve söz rehberini yeniden yazar. Tam klip komutu ise seçtiğiniz yeni MP4 adına çıkar.

```powershell
python sarkilar/mavi-esik/mavi_esik_tam.py
$klasor = "sarkilar/mavi-esik"
python "$klasor/mavi_esik_klip.py" --audio "$klasor/Mavi Esik - vidIQ.mp3" --timings "$klasor/Mavi Esik - Kelime Zamanlari.json" --output "$klasor/Benim Vokalli Klibim.mp4"
```

## Söylenen kelimeyi parlatmak

[Kelime zamanları](Mavi%20Esik%20-%20Kelime%20Zamanlari.json) vidIQ yorumuna aittir. Her dize için söyleniş sırasıyla `[başlangıç, bitiş]` çiftleri tutulur. İcrada atlanan dize boş listedir. Yeni bir ses kaydında aynı sözler söylense bile çiftleri o kayıttan yeniden ölçün.

[Dikey animasyon](2D%20Shorts/animasyon.py) ilk nakaratın **50,425. saniyesinden** başlar. Short’un **10,100. saniyesinde** son nakaratın **141,365. saniyesine** bağlanır. Örneğin kayıttaki 146,505 saniyelik “Mavi”, Short’ta **10,100 + 146,505 − 141,365 = 15,240** saniyede parlar. Ses geçişinde 40 ms çapraz geçiş kullanılır. Başka bir nakarat seçerken `FIRST`, `LAST`, `CUT`, seçilen dize indeksleri ve `edges` kamera kesmelerini birlikte düzenleyin.

## Altı sahneyi yeniden üretmek

[Altı planı birlikte inceleyin.](2D%20Shorts/Mavi%20Esik%20-%20Sahne%20Plani.jpg) Çizimler betikten üretilir. `opening` adımları, `doorway` kapı ve anahtarı, `stairs` merdiveni, `street` eşiği geçişi, `coast` kıyı yolunu, `morning` ise masada çay içen karakteri çizer. `woman` içindeki diz, bilek ve dirsek konumları yürüyüşü ve çay bardağını kaldırma hareketini belirler.

```powershell
$short = "sarkilar/mavi-esik/2D Shorts"
python "$short/sahne_plani.py"
python "$short/kapak.py"
python "$short/animasyon.py" --output "$short/Benim Mavi Esik Shortsum.mp4"
```

İlk iki komut ilgili JPG’leri yeniler. Son komutun ses girdisi `sarkilar/mavi-esik/Mavi Esik - vidIQ.mp3` dosyasıdır. Eski, tek nakaratlık kurgu için [önceki Shorts betiği](mavi_esik_short.py) de arşivde yer alır.
