---
name: bycode-muzik-klip
description: Kodla müzik ve vokal rehberi üretmek, Türkçe sözleri bir icraya hizalamak veya şarkıdan hikâyeli hareketli 2D klip, nakarat Shorts’u ve dikey kapak hazırlamak için kullan.
---

# By Code müzik ve klip üretimi

İstenen aşamadan başla. Beste, tam klip, nakarat Shorts’u ve kapak ayrı teslimlerdir. Var olan bir kayıt veya çizim istendiyse onu temel al. Serkan’ın örnekleri için çalışma dizininde veya sistemin gerçek Masaüstü konumundaki `By Code - Muzik ve Klip Atolyesi` altında `sarkilar/mavi-esik` ve `sarkilar/sensiz-zindan` klasörlerini ara. İlgili şarkının `README.md` dosyası giriş kayıtlarını, kodu ve çıktıları eşleştirir. Başka projede klasörleri o projeden belirle.

## Müzik ve vokal

Duyguyu, ölçüyü, tempo değişimini ve nakaratın girişini belirle. Bağlama, bas, yaylı, davul gibi sesleri beste kodunda üret. Örneğin Mavi Eşik’te `Phrase` her heceyi giriş, nota ve bırakma zamanı ile eşler. Nefes için dize sonuna alan bırak. Ayrı vokal/rehber WAV ile tam eşlikli üretilmiş vokal yorumunu envanterde ayrı belirt. Hazır bir yorumun kendi altyapısı ve zamanlaması olabilir.

## Vokalle parlayan söz

Son montaja girecek ses dosyasını belirle. Varsa o icraya ait kelime aralıklarını kullan. Sadece satır altyazısı varsa vokali dinleyerek, mevcut karaoke vurgularını okuyarak veya uygun bir hizalama aracıyla kelime zamanlarını çıkar. Gerçekleşmeyen dizeleri atla. Nefes ve sessizlikte vurguyu bırak.

Tek kesitte klip zamanı, kaynaktaki kelime zamanı eksi başlangıçtır. Birden çok kesitte her kelimeyi alındığı kesite eşle ve o kesitin klipteki başlangıcını ekle. Çapraz geçiş uzunluğunu çıkış zaman çizelgesinde hesaba kat. Baş, orta ve son sözün sesle aynı eksende kaldığını kontrol et.

## Hikâye, kamera ve çıktı

Sözü somut bir eyleme bağla. Renk ve karakter sürekliliğini mevcut kapak veya sahne resimlerinden al. Önce planları ve kadrajları kur. Karakteri, nesneyi ve çevreyi kameradan bağımsız hareketlendir. Örnek olarak anahtar döndüğünde kapıdan düşen ışığı genişlet veya bırakılan kayığa su izi ekle. Şarkı değiştiğinde motifleri yeniden seç.

Dikey Shorts için istenen süreye göre kare sayısını tam hesapla. 30 fps’de 30 saniye 900 karedir. Kelimeleri telefon ekranında rahat okunacak yerde tut. FFmpeg ile ses ve görüntüyü birleştir. Bir teslim dosyası isteniyorsa, dosyanın iki akışını ve sürelerini doğrula. Özellikle geçmişte görüntü sonradan kesildiyse son kareye kadar çözülebildiğini kontrol et. Çıktıyı kullanıcıya yeni bir dosya olarak ver.

Dikey kapakta şarkı adı küçük önizlemede okunmalı. By Code işaretini başlıktan ayır. Kapaklı MP4 istenirse sessiz bir ek süre oluşturmak yerine mevcut bitiş kartına kapağı yerleştir, sesin ve toplam sürenin korunmasını sağla ve seçilecek kareyi zamanıyla belirt.
