# Sensiz Zindan

Kırmızı bir kâğıt kayık yağmurda elden suya bırakılır. “Sensiz bu dünya bana zindan” dizesinde iskele parmaklıklarıyla karşılaşırız. Finalde kayığın açık suya çıkışı kadrajı genişletir. Koyu lacivert ve kehribar ışık içinde kırmızı renk, planlar arasında gözü yönlendirir.

## Arşivde ne var?

| İstediğiniz parça | Bu klasöre göre dosya |
| --- | --- |
| Şarkının enstrüman ve düzenleme kodu | [sensiz-zindan-song.py](sensiz-zindan-song.py) |
| Shorts’ta kullanılan kayıt | `ses/sensiz-zindan.mp3` |
| Arşivde bulunan diğer müzik sürümü | `ses/sensiz-zindan-acik-kaynak.mp3` |
| Türkçe sözlerin satır zamanları | [Sensiz Zindan - TR.srt](Sensiz%20Zindan%20-%20TR.srt) |
| Tam klibin yayın kopyası | `Sensiz Zindan - Yayin.mp4` |
| Yatay sahne görselleri | [Scene artwork](Scene%20artwork/) |
| Dikey arka planlar, kamera açıları | [Beş sahne resmi](2D%20Shorts/Sahneler/) · [Sekiz planlık pano](2D%20Shorts/Sahne-plani.jpg) |
| Dikey yayın | `2D Shorts/Sensiz Zindan - Kapakli Shorts.mp4` |
| Hareketli klip ve ayrı kapak | `2D Shorts/Sensiz Zindan - 2D Nakarat Shorts.mp4` · [Dikey JPG](2D%20Shorts/Sensiz%20Zindan%20-%20Dikey%20Shorts%20Kapagi.jpg) |

## Müziği koddan üretmek

Düzenleme yaklaşık 74,9 BPM üzerine kuruludur. `FORM` ölçüleri ve akorları sıralar. Bağlama arpejleri, yaylılar, piyano, darbuka vuruşları ve 808 bas NumPy/SciPy ile üretilir. Özgün miks betiği ayrı bir vokal kanalını okur, vokalin geldiği yerlerde altyapıyı hafifçe kısar ve WAV yazar. Pakete bu altyapıyı tek başına üreten `--instrumental` seçeneği de eklendi.

Proje kökünden aşağıdaki komutla yalnızca altyapıyı üretebilirsiniz. Bu işlem ses dosyası indirmeyi gerektirmez ve tam şarkıyı bellekte işler.

```powershell
python sarkilar/sensiz-zindan/sensiz-zindan-song.py --instrumental "sarkilar/sensiz-zindan/Benim Altyapim.wav"
```

Elinizde düzenlemeye göre hizalanmış ayrı vokal kanalı varsa miks ve altyapıyı birlikte yazabilirsiniz. `vokal.mp3` bu örnekte sizin sağlayacağınız kayıttır. Arşivdeki iki MP3 müzik sürümüdür. İzole vokal kanalı bulunmadığı için özgün vokalli miksin birebir yeniden üretimi bu kanalın ayrıca sağlanmasına bağlıdır.

```powershell
python sarkilar/sensiz-zindan/sensiz-zindan-song.py "vokal.mp3" "Benim Miksim.wav" "Benim Altyapim.wav"
```

## Kayığı ve kelimeleri canlandırmak

Dikey planların beş arka planı ImageGen ile üretildi. Bunların üzerine çalışan [Python animasyonu](2D%20Shorts/animasyon.py), kayığın salınımını, yağmur damlalarını, su halkalarını, karakterin adımlarını, atkıyı ve martı kanatlarını çizer. Örneğin kayığın gövdesi `boat`, suda bıraktığı iz `wake`, kamera ve sahne sırası `draw_frame` içindedir.

Short, `ses/sensiz-zindan.mp3` kaydının **102,450–132,450** saniye aralığını kullanır. SRT satır başlangıcını verir. Kelime vurgularının asıl kaynağı betikteki `phrases` listesidir. Buradaki girişler mevcut karaoke klibinin kelime geçişlerinden alınmıştır. “Sen” kayıtta 102,475’te başlar. Dikey kurgudaki karşılığı **102,475 − 102,450 = 0,025 saniye** olur. Kelimeyi düzeltmek için kayıttaki başlangıcı değiştirin. Kesiti değiştirirseniz `START`, `phrases` ve kamera kesimlerini birlikte ayarlayın.

```powershell
$short = "sarkilar/sensiz-zindan/2D Shorts"
python "$short/sahne_plani.py"
python "$short/kapak.py"
python "$short/animasyon.py" --output "$short/Benim Sensiz Zindan Shortsum.mp4"
```

İlk iki komut JPG’leri yeniler. Son komut yerel MP3 ile 30 saniyelik klibi yazar. Aynı icranın başka konumdaki kopyasını kullanmak için `animasyon.py` sonrasına ses dosyasının yolunu ekleyebilirsiniz. Arşivdeki eski karaoke, sözlü video ve diğer montaj `onceki-surumler/` içindedir. Tam yatay yayının eldeki kaynakları sahne resimleri, SRT ve bitmiş MP4’tür.
