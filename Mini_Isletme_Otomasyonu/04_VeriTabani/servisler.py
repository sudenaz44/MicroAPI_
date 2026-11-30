
from pathlib import Path
import sqlite3
import sys

# Proje kök klasörünü (Mini_Isletme_Otomasyonu) Python arama yoluna ekler
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from importlib import import_module

db_mod = import_module("04_VeriTabani.db")
get_connection = db_mod.get_connection


def urun_ekle(ad: str, stok: int, fiyat: float, kritik_stok: int = 5) -> dict:
    if stok < 0 or fiyat <= 0:
        raise ValueError("Stok negatif olamaz ve fiyat 0'dan buyuk olmalidir.")
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO urunler (ad, stok, fiyat, kritik_stok) VALUES (?, ?, ?, ?);",
            (ad.strip(), stok, fiyat, kritik_stok),
        )
        conn.commit()
        return {"id": cur.lastrowid, "ad": ad.strip(), "stok": stok, "fiyat": fiyat, "kritik_stok": kritik_stok}


def urun_listele() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM urunler ORDER BY id DESC;").fetchall()
        return [dict(r) for r in rows]


def stok_guncelle(urun_id: int, yeni_stok: int) -> dict:
    if yeni_stok < 0:
        raise ValueError("Stok negatif olamaz.")
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE urunler SET stok = ? WHERE id = ?;", (yeni_stok, urun_id))
        if cur.rowcount == 0:
            raise LookupError("Urun bulunamadi.")
        conn.commit()
        row = conn.execute("SELECT * FROM urunler WHERE id = ?;", (urun_id,)).fetchone()
        return dict(row)


def musteri_ekle(ad: str, iletisim: str | None = None) -> dict:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO musteriler (ad, iletisim) VALUES (?, ?);",
            (ad.strip(), iletisim.strip() if iletisim else None),
        )
        conn.commit()
        return {"id": cur.lastrowid, "ad": ad.strip(), "iletisim": iletisim}


def musteri_listele() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM musteriler ORDER BY id DESC;").fetchall()
        return [dict(r) for r in rows]


def siparis_olustur(musteri_id: int, urun_id: int, adet: int) -> dict:
    if adet <= 0:
        raise ValueError("Siparis adedi 0'dan buyuk olmalidir.")
    with get_connection() as conn:
        cur = conn.cursor()
        urun = cur.execute("SELECT id, stok FROM urunler WHERE id = ?;", (urun_id,)).fetchone()
        if not urun:
            raise LookupError("Urun bulunamadi.")
        musteri = cur.execute("SELECT id FROM musteriler WHERE id = ?;", (musteri_id,)).fetchone()
        if not musteri:
            raise LookupError("Musteri bulunamadi.")

        cur.execute(
            "INSERT INTO siparisler (musteri_id, urun_id, adet, durum) VALUES (?, ?, ?, 'BEKLIYOR');",
            (musteri_id, urun_id, adet),
        )
        conn.commit()
        row = cur.execute("SELECT * FROM siparisler WHERE id = ?;", (cur.lastrowid,)).fetchone()
        return dict(row)


def satis_yap(musteri_id: int, urun_id: int, adet: int, siparis_id: int | None = None) -> dict:
    if adet <= 0:
        raise ValueError("Satis adedi 0'dan buyuk olmalidir.")
    with get_connection() as conn:
        cur = conn.cursor()
        urun = cur.execute("SELECT id, ad, stok, fiyat FROM urunler WHERE id = ?;", (urun_id,)).fetchone()
        if not urun:
            raise LookupError("Urun bulunamadi.")
        musteri = cur.execute("SELECT id FROM musteriler WHERE id = ?;", (musteri_id,)).fetchone()
        if not musteri:
            raise LookupError("Musteri bulunamadi.")
        if urun["stok"] < adet:
            raise ValueError(f"Yetersiz stok! Mevcut stok: {urun['stok']}, istenen: {adet}")

        yeni_stok = urun["stok"] - adet
        toplam_tutar = round(urun["fiyat"] * adet, 2)

        # Stok düşme + satış kaydı aynı transaction içinde
        cur.execute("UPDATE urunler SET stok = ? WHERE id = ?;", (yeni_stok, urun_id))
        cur.execute(
            """
            INSERT INTO satislar (siparis_id, musteri_id, urun_id, adet, toplam_tutar)
            VALUES (?, ?, ?, ?, ?);
            """,
            (siparis_id, musteri_id, urun_id, adet, toplam_tutar),
        )
        if siparis_id is not None:
            cur.execute("UPDATE siparisler SET durum = 'TAMAMLANDI' WHERE id = ?;", (siparis_id,))

        conn.commit()
        satis_row = cur.execute("SELECT * FROM satislar WHERE id = ?;", (cur.lastrowid,)).fetchone()
        return dict(satis_row)


def satis_listele() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT s.id, s.siparis_id, s.adet, s.toplam_tutar, s.satis_tarihi,
                   m.ad AS musteri_adi, u.ad AS urun_adi
            FROM satislar s
            JOIN musteriler m ON m.id = s.musteri_id
            JOIN urunler u ON u.id = s.urun_id
            ORDER BY s.id DESC;
            """
        ).fetchall()
        return [dict(r) for r in rows]


def kritik_stok_listele() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM urunler WHERE stok <= kritik_stok ORDER BY stok ASC;"
        ).fetchall()
        return [dict(r) for r in rows]