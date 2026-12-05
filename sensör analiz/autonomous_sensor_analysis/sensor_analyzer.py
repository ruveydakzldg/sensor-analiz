from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class SensorStatistics:
    """Temel sensör istatistiklerini tutan veri sınıfı."""

    total_records: int
    average_speed_kmh: float
    average_distance_m: float
    closest_obstacle_m: float


class AutonomousSensorAnalyzer:
    """Otonom araç sensör verilerini okuyan, analiz eden ve güvenlik raporu üreten sınıf."""

    REQUIRED_COLUMNS = (
        "timestamp",
        "vehicle_speed_kmh",
        "obstacle_distance_m",
        "sensor_type",
    )

    def __init__(self, csv_path: Path, critical_distance_m: float = 5.0) -> None:
        # CSV dosya yolu ve kritik güvenlik eşiği (metre) tanımlanır
        self.csv_path = Path(csv_path)
        self.critical_distance_m = critical_distance_m
        self.sensor_df: pd.DataFrame | None = None

    def load_data(self) -> pd.DataFrame:
        """CSV dosyasını Pandas ile okur ve gerekli sütunları doğrular."""
        if not self.csv_path.exists():
            raise FileNotFoundError(f"Veri dosyası bulunamadı: {self.csv_path}")

        df = pd.read_csv(self.csv_path)

        # Beklenen sütunların veri setinde bulunup bulunmadığını kontrol et
        missing_columns = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Eksik sütunlar tespit edildi: {', '.join(missing_columns)}")

        if df.empty:
            raise ValueError("Sensör veri seti boş.")

        self.sensor_df = df
        return self.sensor_df

    def _ensure_data_loaded(self) -> pd.DataFrame:
        """Veri henüz yüklenmediyse otomatik olarak yükler."""
        if self.sensor_df is None:
            return self.load_data()
        return self.sensor_df

    def compute_statistics(self) -> SensorStatistics:
        """Hız ve engel mesafesi verilerini NumPy dizilerine çevirerek istatistikleri hesaplar."""
        df = self._ensure_data_loaded()

        # İlgili sütunları NumPy dizilerine dönüştür
        speed_array = df["vehicle_speed_kmh"].to_numpy(dtype=float)
        distance_array = df["obstacle_distance_m"].to_numpy(dtype=float)

        # Ortalama hız, ortalama engel mesafesi ve en yakın engel mesafesini hesapla
        average_speed_kmh = float(np.mean(speed_array))
        average_distance_m = float(np.mean(distance_array))
        closest_obstacle_m = float(np.min(distance_array))

        return SensorStatistics(
            total_records=len(df),
            average_speed_kmh=average_speed_kmh,
            average_distance_m=average_distance_m,
            closest_obstacle_m=closest_obstacle_m,
        )

    def filter_critical_events(self) -> pd.DataFrame:
        """Kritik güvenlik eşiğinin altındaki tehlikeli engel kayıtlarını filtreler."""
        df = self._ensure_data_loaded()

        # Kritik mesafeden daha yakın olan engelleri filtrele ve mesafeye göre sırala
        critical_mask = df["obstacle_distance_m"] < self.critical_distance_m
        critical_df = df.loc[critical_mask].sort_values(by="obstacle_distance_m", ascending=True)
        return critical_df.reset_index(drop=True)

    def print_summary_report(self) -> None:
        """Genel istatistikleri ve kritik güvenlik olaylarını terminalde özetler."""
        stats = self.compute_statistics()
        critical_df = self.filter_critical_events()
        df = self._ensure_data_loaded()

        print("=" * 64)
        print("OTONOM ARAÇ SENSÖR VERİSİ ANALİZ RAPORU")
        print("=" * 64)
        print(f"Veri Kaynağı                : {self.csv_path.name}")
        print(f"Toplam Ölçüm Sayısı         : {stats.total_records}")
        print(f"Ortalama Araç Hızı          : {stats.average_speed_kmh:.2f} km/sa")
        print(f"Ortalama Engel Mesafesi     : {stats.average_distance_m:.2f} m")
        print(f"En Yakın Engel Mesafesi     : {stats.closest_obstacle_m:.2f} m")
        print(f"Kritik Güvenlik Eşiği       : < {self.critical_distance_m:.2f} m")
        print("-" * 64)

        # Sensör tiplerine göre ölçüm dağılımını yazdır
        sensor_counts = df["sensor_type"].value_counts()
        print("Sensör Tipi Dağılımı:")
        for sensor_name, count in sensor_counts.items():
            print(f"  - {sensor_name:<12}: {count} kayıt")

        print("-" * 64)
        critical_count = len(critical_df)
        if critical_count == 0:
            print("KRİTİK UYARI: Eşik değerin altında tehlikeli durum tespit edilmedi.")
        else:
            print(
                f"KRİTİK UYARI: {critical_count} adet tehlikeli yakınlık durumu tespit edildi!"
            )
            print()
            print(f"{'Zaman Damgası':<22} {'Sensör':<12} {'Hız (km/sa)':>12} {'Mesafe (m)':>12}")
            print("-" * 64)
            for _, row in critical_df.iterrows():
                print(
                    f"{row['timestamp']:<22} "
                    f"{row['sensor_type']:<12} "
                    f"{row['vehicle_speed_kmh']:>12.1f} "
                    f"{row['obstacle_distance_m']:>12.2f}"
                )
        print("=" * 64)


def configure_console_encoding() -> None:
    """Windows terminalinde Türkçe karakterlerin düzgün görünmesini sağlar."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    """Ana çalıştırma fonksiyonu."""
    configure_console_encoding()

    # Betik ile aynı dizinde bulunan sensor_data.csv dosyasını hedefle
    default_csv_path = Path(__file__).resolve().parent / "sensor_data.csv"

    analyzer = AutonomousSensorAnalyzer(csv_path=default_csv_path, critical_distance_m=5.0)
    analyzer.load_data()
    analyzer.print_summary_report()


if __name__ == "__main__":
    main()
