# Çeviri

Python ve PySide6 ile geliştirilen, koyu temalı, bağımsız masaüstü çeviri uygulaması.

![ceviri_programi](ceviri.png)


Uygulama metinlerin kaynak dilini otomatik algılar ve İngilizce ↔ Türkçe çeviri yapar. Uzun metinleri daha küçük isteklere ayırarak sırayla işler; çeviri ilerlemesini, kısmi sonucu ve hata durumlarını arayüzde gösterir.

> **Durum:** Hobi amaçlı geliştirilen erken sürüm. Çeviri için kullanılan Google Translate web uç noktası resmî ve garantili bir API değildir; davranışı veya erişilebilirliği değişebilir.

## Özellikler

- Otomatik kaynak dil algılama.
- İngilizce → Türkçe ve Türkçe → İngilizce çeviri yönleri.
- Uzun metinleri UTF-8 karakterlerini bölmeden parçalara ayırma ve sırayla çevirme.
- Çeviri ilerlemesini gösterme ve işlemi iptal etme.
- Giriş metnini panodan alma, sonucu panoya kopyalama.
- Koyu arayüz ve kaydırılabilir metin alanları.
- Pencere boyutunu/konumunu, hedef dili ve “Üstte tut” tercihini hatırlama.
- Niri altında uygulama içi başlık çubuğu; diğer masaüstlerinde yerel pencere dekorasyonu.
- Linux uygulama menüsüne kullanıcı bazında kurulum betiği.

## Gereksinimler

- Python **3.10–3.15** (PySide6 6.12.1 ile uyumlu sürüm aralığı).
- İnternet bağlantısı.
- PySide6 6.12.1.

Geliştirme sırasında test edilen ortam: Python 3.14.10, PySide6 6.12.1, Linux/Wayland ve Niri.

## Linux kurulumu

Depoyu klonlayın:

```bash
git clone https://github.com/ozgurer34/ceviri.git
cd ceviri
```

Sanal ortam oluşturun ve etkinleştirin:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Bağımlılıkları kurun:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Uygulamayı başlatın:

```bash
python main.py
```

veya:

```bash
chmod +x run.sh
./run.sh
```

### Linux uygulama menüsüne ekleme

Sanal ortam kurulduktan sonra:

```bash
chmod +x install-desktop.sh
./install-desktop.sh
```

Bu işlem yalnızca mevcut kullanıcı hesabına `ceviri.desktop` başlatıcı kaydını ve simgeyi kurar. Yönetici (`sudo`) yetkisi gerekmez. Noctalia Launcher, KDE menüsü ve diğer freedesktop uyumlu başlatıcılarda **Çeviri** adıyla aranabilir.

Menü kaydını kaldırmak için:

```bash
./uninstall-desktop.sh
```

Bu işlem kaynak kodu veya sanal ortamı silmez.

## Windows kurulumu

Python 3.10–3.15 sürümlerinden birini kurun. Proje klasöründe PowerShell açın ve çalıştırın:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Windows için Linux `.desktop` kurulum betikleri kullanılmaz. İleride Windows paketlemesi ayrıca eklenebilir.

## macOS kurulumu

Python 3.10–3.15 sürümlerinden birini kurduktan sonra Terminal'de:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

macOS için Linux `.desktop` kurulum betikleri kullanılmaz. İleride `.app` paketlemesi ayrıca eklenebilir.

## Kullanım

1. Uygulamayı açın.
2. Çevrilecek metni yazın veya **Panodan al** düğmesini kullanın.
3. Hedef yönü **EN → TR** veya **TR → EN** olarak seçin.
4. **Çevir** düğmesine basın.
5. Gerekirse işlemi **İptal** düğmesiyle durdurun veya sonucu panoya kopyalayın.

Kaynak dil otomatik algılanır. Hedef dil şu an Türkçe veya İngilizcedir.

## Niri ve pencere davranışı

Niri altında uygulama, Niri ortamını algıladığında kendi başlık çubuğunu gösterir. Başlık çubuğunda büyütme/normal boyuta döndürme ve kapatma kontrolleri bulunur. Niri geleneksel minimize davranışını sağlamadığından uygulama bu ortamda minimize düğmesi göstermez.

KDE ve diğer masaüstlerinde pencere dekorasyonunu pencere yöneticisi sağlar. **Üstte tut** seçeneğinin sonucu Wayland oturumu ve pencere yöneticisinin desteğine bağlıdır.

## Çeviri servisi ve gizlilik

Uygulama çeviri isteği için şu Google Translate web uç noktasını kullanır:

`https://translate.googleapis.com/translate_a/single`

Bu, Google Cloud Translation'ın resmî API'si değildir. API anahtarı veya uygulama içinde tanımlanmış bir Google Cloud hesabı gerektirmez; ancak Google bu uç noktayı değiştirebilir, sınırlayabilir veya erişimi engelleyebilir. Bu nedenle hizmet kesintisiz çalışma garantisi vermez.

Çevrilecek metinler çeviri yapılırken Google sunucularına gönderilir. Parola, kişisel veri, gizli iş bilgisi veya üçüncü taraflarla paylaşma izniniz olmayan içerikleri bu uygulamaya göndermeyin. Uygulama kaynak metinleri ve çeviri sonuçlarını diske kaydetmez; yalnızca pencere ve tercih ayarları `QSettings` ile saklanır.

## Proje yapısı

```text
ceviri/
├── assets/
│   └── ceviri_logo.svg
├── main.py
├── requirements.txt
├── run.sh
├── install-desktop.sh
├── uninstall-desktop.sh
├── .gitignore
└── README.md
```

## Geliştirme notları

- Arayüz ve HTTP istekleri PySide6/Qt ile yürütülür. Çeviri istekleri `QNetworkAccessManager` üzerinden asenkron yapılır.
- Kullanıcı tercihleri `QSettings` ile saklanır.
- Sanal ortam (`.venv`) Git deposuna eklenmemelidir.

## Lisans

Bu proje için henüz bir açık kaynak lisansı seçilmedi. Lisans eklenene kadar kodun yeniden dağıtılması veya değiştirilmesi için açık bir izin verilmiş sayılmaz.
