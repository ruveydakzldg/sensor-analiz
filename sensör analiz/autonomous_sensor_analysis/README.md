# Otonom Araç Sensör Verisi Analizi

Uludağ Üniversitesi Yapay Zeka Topluluğu (TALOS) 3. Hafta 

kapsamında geliştirilen örnek otonom araç sensör verisi analiz projesidir.

## Proje Yapısı

```text
autonomous_sensor_analysis/
├── sensor_data.csv       # Örnek otonom araç sensör telemetri verisi (22 kayıt)
├── sensor_analyzer.py    # Pandas ve NumPy tabanlı analiz betiği
└── README.md             # Proje dokümantasyonu
```

## Özellikler

- `AutonomousSensorAnalyzer` sınıfı ile nesne yönelimli (OOP) mimari
- Pandas ile `sensor_data.csv` verisinin okunması ve sütun doğrulaması
- NumPy dizileri üzerinden ortalama hız (`np.mean`), ortalama engel mesafesi (`np.mean`) ve en yakın engel mesafesi (`np.min`) hesaplamaları
- 5 metreden yakın engellerin kritik güvenlik eşiği olarak filtrelenmesi ve terminalde özet raporlanması

## Kurulum ve Çalıştırma

Gerekli kütüphaneler:
- Python 3.10+
- `pandas`
- `numpy`

Projeyi çalıştırmak için:

```bash
python sensor_analyzer.py
```
