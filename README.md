# By Code · Müzik ve Klip Atölyesi

Bir şarkının koddan ekrana nasıl geldiğini iki Türkçe örnekle inceleyin. **Mavi Eşik**’te bir adımın ritmi, mavi bir kapının açılışına dönüşüyor. **Sensiz Zindan**’da nakaratı, yağmurda süzülen kırmızı bir kâğıt kayık taşıyor. İki örnekte de sesi, çizimi ve vokalle parlayan kelimeleri ayrı ayrı düzenleyebilirsiniz.

| Mavi Eşik | Sensiz Zindan |
| --- | --- |
| [![Mavi Eşik sahne planı](sarkilar/mavi-esik/2D%20Shorts/Mavi%20Esik%20-%20Sahne%20Plani.jpg)](sarkilar/mavi-esik/) | [![Sensiz Zindan sahne planı](sarkilar/sensiz-zindan/2D%20Shorts/Sahne-plani.jpg)](sarkilar/sensiz-zindan/) |
| Kodla sentezlenen 12/8 beste, ayrı bir vidIQ vokalli yorum, altı hareketli çizim | Kodla düzenlenen arabesk altyapı, söz zamanlamaları, beş resimden sekiz kamera planı |
| [Mavi Eşik üretim rehberi](sarkilar/mavi-esik/README.md) | [Sensiz Zindan üretim rehberi](sarkilar/sensiz-zindan/README.md) |

## Yeni şarkılar için dört üretim katmanı

1. **Beste ve aranjman.** Python ile sözleri, melodiyi ve eşliği kurun. Davul, bas, armoni ve ana enstrümanı aynı anda başlayan ayrı WAV dosyaları olarak teslim edin.
2. **Vokal kaydı ve icra.** Ardour'da vokali kaydedin veya kullanım izni olan kuru vokali içeri alın. Seçtiğiniz ana performansı, çift vokalleri ve armonileri ayrı kanallarda saklayın.
3. **Miks ve yerel master.** Ardour'da kanalları dengeleyin. Stereo miks, enstrümantal ve yerel master adayını dışa aktarın. FFmpeg ve ffprobe ile teslim dosyasının seviyesini ve biçimini kontrol edin.
4. **Suno ile son dinleme.** Bu aşamayı üstlenen prodüktör Suno Pro kullanır. Yüklediğiniz kayıtta Remaster → Subtle sunuluyorsa bir aday üretin. Yerel master ile aynı ses yüksekliğinde dinleyip sözleri, vokal karakterini ve enstrümanları en iyi aktaran sürümü seçin.

Kurulum bağlantıları, kayıt ekipmanı ve her katmanın teslim ölçütleri için [müzik üretim gereksinimlerine](URETIM-GEREKSINIMLERI.md) bakın.

## İlk deneme

Komutlar Windows PowerShell içindir. Python 3.10 veya üstü gerekir. Proje klasöründe aşağıdaki komutlarla bağımlılıkları kurup **Mavi Eşik demosunu** üretebilirsiniz. Son komut stereo WAV’ı betiğin yanına yazar. Masaüstü arşivinde bu WAV’ın hazır bir kopyası da vardır.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe sarkilar/mavi-esik/demo/mavi_esik.py
```

Şarkı rehberlerindeki `python` komutları için bu ortamı `.\.venv\Scripts\Activate.ps1` ile etkinleştirin veya doğrudan `.\.venv\Scripts\python.exe` kullanın. Video işlemleri için `ffmpeg` ve `ffprobe` PATH üzerinde olmalı. Yatay klibin sözleri FFmpeg’in `ass` filtresini, MP4 çıkışları `libx264` ve AAC kodlayıcılarını kullanır. Dikey örnekler orijinal tipografiyi Windows’un Georgia, Segoe UI ve Impact fontlarından alır. Başka bir sistemde betiklerdeki font yollarını Türkçe glif içeren yerel fontlarla değiştirin.

**Ses dosyası olmadan görsel bir örnek üretmek için** aşağıdaki komutu çalıştırın. Beş resimden kayık, su, karakter ve kamera hareketlerini hesaplayıp sekiz kareyi tek bir JPG’ye basar.

```powershell
python "sarkilar/sensiz-zindan/2D Shorts/sahne_plani.py"
```

## Üretim sırası

1. **Besteyi ve sözü kurun.** Tempo, akorlar ve bölüm sırası müzik betiğindedir. Mavi Eşik’te rehber WAV heceye bir nota verir. Dize sonundaki sessizlik şarkıcının nefesidir.
2. **Klipte kullanılacak kaydı seçin.** Vokalli bir yorumun tempo ve duraklamaları prova altyapısından ayrılabilir. Kelime zamanlarını klibe girecek kayıttan alın.
3. **Nakarat kurgusunu kesin.** Tek kesitte yerel zaman, kelimenin kaynak zamanı eksi kesit başlangıcıdır. İki nakarat birleştirilirse ikinci kesitin klipte başladığı süreyi de ekleyin. Sayısal örnekler şarkı rehberlerinde.
4. **Sahnede neyin hareket edeceğine karar verin.** Her söz için bir nesne ve bir eylem seçin. Mavi Eşik’te menteşe dönerken ışık büyür. Sensiz Zindan’da el geri çekilirken kayık akıntıyla ilerler. Kamera, bu hareketleri izler.
5. **Ses ve görüntüyü birleştirin.** Python kareleri sırayla FFmpeg’e gönderir. Her kelimenin vurgusunu aynı zaman ekseninde çizin. Dikey klipler 1080 × 1920, 30 fps ve 30 saniyedir.
6. **Kapağı yerleştirin.** Her şarkının `kapak.py` dosyası sahneden özgün bir 9:16 JPG üretir. Ortak [By Code işareti](marka/by-code.png) başlıktan ayrı durur. Kapaklı MP4’lerde 29,5. saniye kapak olarak seçilebilir.

## Kapaklı Shorts nasıl hazırlanır?

Aşağıdaki örneği proje kökünden çalıştırın. Mavi Eşik’in mevcut sesini aynen kopyalar, son 0,8 saniyeye kapağı ekler ve sonucu yeni dosyaya yazar. Sensiz Zindan için üç dosya adını onun rehberindekilerle değiştirin.

```powershell
$klasor = "sarkilar/mavi-esik/2D Shorts"
ffmpeg -n -i "$klasor/Mavi Esik - Hareketli 2D Shorts.mp4" -i "$klasor/Mavi Esik - Dikey Shorts Kapagi.jpg" -filter_complex "[0:v][1:v]overlay=enable='gte(t,29.2)'[v]" -map "[v]" -map 0:a:0 -c:v libx264 -threads 3 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$klasor/Benim Kapakli Shortsum.mp4"
```

## Masaüstü arşivi ve GitHub

Masaüstü kopyasında ses kayıtları ve bitmiş videolar şarkıların yanında durur. Her iki şarkıda da son dikey yayını `2D Shorts/*Kapakli Shorts.mp4` altında bulabilirsiniz. Önceki klip sürümlerinin yeri `onceki-surumler/` klasörüdür.

Git’e girecek dosyalar kod, Türkçe sözler, zamanlamalar, sahne resimleri, kapaklar, rehberler ve [Codex skill’idir](skills/bycode-muzik-klip/SKILL.md). Ses ve video uzantılarını [.gitignore](.gitignore) yerel arşivde tutar. Bu nedenle temiz bir klonda müzik sentezi, sahne planı ve kapak üretimiyle hemen çalışılabilir. Birebir vokalli render için ilgili rehberde adı verilen kaydı yerleştirin. Yerel depoda `git status --short --untracked-files=all` paylaşılacak dosyaları gösterir.

## Codex ile yeni bir şarkı yapmak

Bu bilgisayarda skill kişisel Codex skill dizinine de kuruludur. Başka bir bilgisayarda deponun `skills/bycode-muzik-klip` klasörünü Codex’in kişisel `skills` dizinine kopyalayabilirsiniz. Yeni bir istekte örneğin şöyle çağırın:

> $bycode-muzik-klip — Bu vokalli kaydın nakaratından 30 saniyelik bir Shorts hazırla. Sahne renklerini kapaktan al, söylenen kelimeleri parlat ve ayrı bir dikey kapak çıkar.
