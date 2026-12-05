# Otonom Araç Sensör Verisi Analizi

Otonom araçlardan toplanan sensör telemetri verilerini **Pandas** ve **NumPy** kullanarak doğrulayan, temel hız/mesafe istatistiklerini hesaplayan ve belirlenen güvenlik eşiğinin altındaki kritik engel kayıtlarını raporlayan Python tabanlı analiz projesi.

## Proje Yapısı

```text
autonomous_sensor_analysis/
├── sensor_data.csv       # 22 kayıttan oluşan örnek otonom araç sensör telemetri verisi
├── sensor_analyzer.py    # Veri doğrulama, istatistik hesaplama ve raporlama betiği
└── README.md             # Proje dokümantasyonu
```

## Özellikler

- **Nesne Yönelimli Mimari:** Veri yükleme, doğrulama, analiz ve raporlama adımları `AutonomousSensorAnalyzer` sınıfı altında modüler şekilde toplanmıştır.
- **Şema ve Veri Doğrulama:** CSV dosyasının varlığı, zorunlu sütunların eksiksizliği ve veri setinin boş olup olmadığı otomatik olarak kontrol edilir.
- **NumPy ile Sayısal Analiz:** Hız ve engel mesafesi sütunları `float` tipinde NumPy dizilerine dönüştürülerek ortalama araç hızı (`np.mean`), ortalama engel mesafesi (`np.mean`) ve en yakın engel mesafesi (`np.min`) hesaplanır.
- **Kritik Güvenlik Filtrelemesi:** `critical_distance_m` (varsayılan `5.0` m) eşiğinin altındaki (`<`) kayıtlar filtrelenir ve en yakın engelden başlanarak artan mesafeye göre sıralanır.
- **Sensör Dağılımı ve Özet Rapor:** Sensör tiplerine göre kayıt sayıları hesaplanır ve tüm sonuçlar terminalde okunaklı bir tablo halinde sunulur.
- **Windows UTF-8 Desteği:** `configure_console_encoding()` fonksiyonu ile Windows terminalinde Türkçe karakterlerin bozulmadan görüntülenmesi sağlanır.

## Veri Seti Yapısı (`sensor_data.csv`)

Örnek veri seti, `2026-12-05T09:00:00` ile `2026-12-05T09:00:21` aralığında saniyelik olarak kaydedilmiş **22** ölçüm içerir. Betiğin çalışabilmesi için CSV dosyasında aşağıdaki dört zorunlu sütunun bulunması gerekir:

| Sütun Adı | Açıklama | Veri Tipi / Birim | Örnek Değer |
| :--- | :--- | :--- | :--- |
| `timestamp` | Ölçümün alındığı zaman damgası | Metin (ISO-8601) | `2026-12-05T09:00:00` |
| `vehicle_speed_kmh` | Aracın anlık hızı | Ondalıklı sayı (`km/sa`) | `45.2` |
| `obstacle_distance_m` | Algılanan engele olan mesafe | Ondalıklı sayı (`m`) | `18.4` |
| `sensor_type` | Ölçümü yapan sensör türü | Metin (`LiDAR`, `Radar`, `Camera`, `Ultrasonic`) | `LiDAR` |

## Kod Mimarisi (`sensor_analyzer.py`)

### `SensorStatistics`
Analiz çıktısını değişmez (`@dataclass(frozen=True)`) bir yapıda saklayan veri sınıfıdır:
- `total_records` (`int`): Toplam ölçüm sayısı.
- `average_speed_kmh` (`float`): Ortalama araç hızı (`km/sa`).
- `average_distance_m` (`float`): Ortalama engel mesafesi (`m`).
- `closest_obstacle_m` (`float`): Kaydedilen en yakın engel mesafesi (`m`).

### `AutonomousSensorAnalyzer`
Ana analiz sınıfıdır. Başlatılırken `csv_path` ve isteğe bağlı `critical_distance_m` (varsayılan `5.0`) parametrelerini alır.

- `load_data() -> pd.DataFrame`: CSV dosyasını okur, `REQUIRED_COLUMNS` içindeki sütunları kontrol eder ve DataFrame'i belleğe yükler.
- `_ensure_data_loaded() -> pd.DataFrame`: Veri henüz yüklenmemişse analiz metotları çağrıldığında `load_data()` metodunu otomatik tetikler.
- `compute_statistics() -> SensorStatistics`: Hız ve mesafe verilerini NumPy dizilerine çevirerek özet istatistikleri hesaplar.
- `filter_critical_events() -> pd.DataFrame`: `obstacle_distance_m < critical_distance_m` koşulunu sağlayan satırları süzer ve mesafeye göre küçükten büyüğe sıralar.
- `print_summary_report() -> None`: Genel istatistikleri, sensör tipi dağılımını ve kritik yakınlık uyarılarını terminalde yazdırır.

## Gereksinimler ve Kurulum

- **Python:** 3.10 veya üzeri (tip belirteçlerinde `pd.DataFrame | None` sözdizimi kullanıldığı için)
- **Bağımlılıklar:** `pandas`, `numpy`

Gerekli paketleri kurmak için:

```bash
pip install pandas numpy
```

## Kullanım

### 1. Terminal Üzerinden Çalıştırma

Betik doğrudan çalıştırıldığında, aynı dizindeki `sensor_data.csv` dosyasını ve `5.0` metre kritik güvenlik eşiğini kullanır:

```bash
cd autonomous_sensor_analysis
python sensor_analyzer.py
```

### 2. Başka Bir Python Dosyasından Kullanım

Farklı bir veri dosyası veya özel bir kritik mesafe eşiği ile sınıfı doğrudan içe aktarabilirsiniz:

```python
from pathlib import Path
from sensor_analyzer import AutonomousSensorAnalyzer

analyzer = AutonomousSensorAnalyzer(
    csv_path=Path("sensor_data.csv"),
    critical_distance_m=6.0,
)
stats = analyzer.compute_statistics()
critical_events = analyzer.filter_critical_events()
analyzer.print_summary_report()
```

## Örnek Çıktı

Varsayılan `sensor_data.csv` dosyası ile çalıştırıldığında üretilen rapor:

```text
================================================================
OTONOM ARAÇ SENSÖR VERİSİ ANALİZ RAPORU
================================================================
Veri Kaynağı                : sensor_data.csv
Toplam Ölçüm Sayısı         : 22
Ortalama Araç Hızı          : 37.56 km/sa
Ortalama Engel Mesafesi     : 11.94 m
En Yakın Engel Mesafesi     : 2.40 m
Kritik Güvenlik Eşiği       : < 5.00 m
----------------------------------------------------------------
Sensör Tipi Dağılımı:
  - LiDAR       : 9 kayıt
  - Radar       : 6 kayıt
  - Camera      : 4 kayıt
  - Ultrasonic  : 3 kayıt
----------------------------------------------------------------
KRİTİK UYARI: 6 adet tehlikeli yakınlık durumu tespit edildi!

Zaman Damgası          Sensör        Hız (km/sa)   Mesafe (m)
----------------------------------------------------------------
2026-12-05T09:00:07    Ultrasonic           18.5         2.40
2026-12-05T09:00:06    Ultrasonic           25.1         3.20
2026-12-05T09:00:17    Radar                27.0         3.90
2026-12-05T09:00:08    LiDAR                12.0         4.10
2026-12-05T09:00:16    LiDAR                35.6         4.50
2026-12-05T09:00:05    Radar                34.4         4.80
================================================================
```

## Hata Yönetimi

`load_data()` metodu veri bütünlüğünü korumak için aşağıdaki durumlarda açıklayıcı hatalar fırlatır:

- **`FileNotFoundError`**: Belirtilen `csv_path` konumunda dosya bulunamadığında.
- **`ValueError` (Eksik Sütun)**: Zorunlu sütunlardan (`timestamp`, `vehicle_speed_kmh`, `obstacle_distance_m`, `sensor_type`) biri veya birkaçı CSV dosyasında yer almadığında.
- **`ValueError` (Boş Veri Seti)**: CSV dosyası geçerli başlıklara sahip olsa bile hiç veri satırı içermediğinde.
