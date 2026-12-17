# Akıllı Belge Tarayıcı

Fotoğraftaki sayfanın dört köşesini bulur, perspektifini düzeltir ve tek sayfalık PDF, JPEG veya PNG kaydeder.

![Arayüzde filtre seçimi ve elle düzeltme](demo/demo.gif)

**Yusuf Karabulut** · Kastamonu Üniversitesi, Tosya MYO · Görüntü İşleme Teknikleri · Bireysel proje 2

## Başlatma

Windows’ta arşivin tamamını çıkarın. Gerekli paketler Anaconda ortamında kuruluysa Baslat.bat dosyasına çift tıklayın. Bu dosya önce proje içindeki .venv ortamını, sonra kullanıcı klasöründeki Anaconda’yı, ardından sistemdeki Python’u dener. Uygulama örnek görüntüyle açılır.

Yeni bir Windows ortamı için Tk desteği bulunan Python 3.14 ile proje klasöründe aşağıdaki komutları çalıştırın.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Aktif bir Anaconda ortamında alternatif olarak `python -m pip install -r requirements.txt` ve `python app.py` yeterlidir. Uygulama paketler kurulduktan sonra çevrimdışı çalışır. Temel görüntü işlemleri OpenCV ve NumPy ile yapılır. Tkinter ekranı yönetir. Pillow dosya girişi, görüntü gösterimi ve PDF kaydı için kullanılır.

## Kullanım

1. **Dosya aç** ile görüntü seçin veya **Webcam** üzerinden tek kare alın. Kamera izni yoksa dosya girişini kullanın.
2. Yeşil noktaları sayfanın köşelerine taşıyıp bırakın. **Yeniden bul** otomatik seçimi geri getirir ve dönüşü sıfırlar.
3. Renkli, gri, kontrast veya siyah beyaz görünümü seçin. Eşik C yalnızca siyah beyaz modunu etkiler. Başlangıç değeri 11’dir.
4. Gerekirse 90° döndürün. **Farklı kaydet** ile PDF, PNG veya JPEG seçin.

![Program ekranı](demo/ekran.png)

## Yöntem

[src/tarama.py](src/tarama.py) gri tonlama, 5×5 Gauss, Canny (75/200), 5×5 kapama ve kontur yaklaşımıyla dışbükey dörtgen arar. Tespit kopyasının uzun kenarı en çok 1200 pikseldir. Köşeler çalışma görüntüsünün ölçeğine geri taşınır. Perspektif düzeltmesi dört eşleşmeye dayanır. Ek özellikler arasında elle düzeltme, yerel kontrast (CLAHE), ayarlanabilir uyarlamalı eşikleme, döndürme ve PDF çıktısı vardır.

## Deney ve test

[Çalıştırılmış defter](notebooks/yontemler.ipynb) ara görüntüleri içerir. Yeniden çalıştırmak için aynı ortamda `python -m pip install jupyterlab ipykernel` ve ardından `python -m jupyterlab notebooks/yontemler.ipynb` komutlarını kullanın. Uygulama için Jupyter gerekmez.

Proje kökünde `python -m unittest -v test_taramasi` altı testi çalıştırır. Hazır örnekler ornekler klasöründedir. Test görüntülerini yeniden üretmek için Arial yazı tipinin kurulu olduğu Windows ortamında `python ornek_uret.py` çalıştırılabilir.

| Sentetik örnek | Beklenen davranış |
| --- | --- |
| plan.jpg | Dört köşe bulunur ve tablo düzelir. |
| golge.jpg | Değişken aydınlatmada sınır bulunur. |
| soluk.jpg | Düşük kontrastta elle seçim gerekir. |

![Düşük kontrastlı örnekte elle seçim](demo/elle.png)

Üç örnek genel başarı oranını ölçmez. Sayfanın tamamını sade ve koyu bir zemin üzerinde çekin. Çok küçük sayfalar, güçlü arka plan çerçeveleri, katlanmış kâğıt ve yansıma sonucu etkiler. PDF görüntü içerir. Metin tanıma yapılmaz.
