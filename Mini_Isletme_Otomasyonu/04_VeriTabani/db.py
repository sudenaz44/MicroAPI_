import sqlite3
from pathlib import Path

# Veri tabanı dosyasını 04_VeriTabani klasörü içine kaydedeceğiz
DB_PATH = Path(__file__).resolve().parent / "mini_isletme.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Satırlara sütun adıyla erişmek için
    conn.execute("PRAGMA foreign_keys = ON;")  # İlişki kurallarını aktif tutar
    return conn


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS urunler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ad TEXT NOT NULL UNIQUE,
                stok INTEGER NOT NULL DEFAULT 0,
                fiyat REAL NOT NULL,
                kritik_stok INTEGER NOT NULL DEFAULT 5
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS musteriler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ad TEXT NOT NULL,
                iletisim TEXT
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS siparisler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                musteri_id INTEGER NOT NULL,
                urun_id INTEGER NOT NULL,
                adet INTEGER NOT NULL,
                durum TEXT NOT NULL DEFAULT 'BEKLIYOR',
                olusturma_tarihi TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (musteri_id) REFERENCES musteriler(id),
                FOREIGN KEY (urun_id) REFERENCES urunler(id)
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS satislar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                siparis_id INTEGER,
                musteri_id INTEGER NOT NULL,
                urun_id INTEGER NOT NULL,
                adet INTEGER NOT NULL,
                toplam_tutar REAL NOT NULL,
                satis_tarihi TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (siparis_id) REFERENCES siparisler(id),
                FOREIGN KEY (musteri_id) REFERENCES musteriler(id),
                FOREIGN KEY (urun_id) REFERENCES urunler(id)
            );
        """)

        # Tablo boşsa test için birkaç başlangıç kaydı ekleyelim
        cursor.execute("SELECT COUNT(*) AS sayi FROM urunler;")
        if cursor.fetchone()["sayi"] == 0:
            cursor.executemany(
                "INSERT INTO urunler (ad, stok, fiyat, kritik_stok) VALUES (?, ?, ?, ?);",
                [
                    ("Termos 1L", 12, 650.0, 5),
                    ("Defter A5", 4, 120.0, 5),
                    ("Kahve Cekirdegi 500g", 20, 480.0, 6),
                ],
            )

        cursor.execute("SELECT COUNT(*) AS sayi FROM musteriler;")
        if cursor.fetchone()["sayi"] == 0:
            cursor.executemany(
                "INSERT INTO musteriler (ad, iletisim) VALUES (?, ?);",
                [
                    ("Kadikoy Merkez Cafe", "5550101122"),
                    ("Ayse Yilmaz", "ayse@ornek.com"),
                ],
            )

        conn.commit()


if __name__ == "__main__":
    init_db()
    print(f"Veri tabani hazir: {DB_PATH}")