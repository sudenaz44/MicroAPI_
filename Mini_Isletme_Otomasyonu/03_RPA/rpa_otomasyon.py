from datetime import datetime
from importlib import import_module
from pathlib import Path
import sys
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

servisler = import_module("04_VeriTabani.servisler")
RAPOR_DIR = Path(__file__).resolve().parent / "raporlar"


def rpa_calistir() -> Path:
    RAPOR_DIR.mkdir(parents=True, exist_ok=True)

    urunler = servisler.urun_listele()
    musteriler = servisler.musteri_listele()
    satislar = servisler.satis_listele()
    kritik_urunler = servisler.kritik_stok_listele()

    # 1. Kritik stok kontrolü ve uyarı çıktısı
    uyari_satirlari = []
    if kritik_urunler:
        print("=== KRITIK STOK UYARISI ===")
        for u in kritik_urunler:
            mesaj = f"UYARI: '{u['ad']}' kritik seviyede! Stok: {u['stok']} (Sinir: {u['kritik_stok']})"
            print(mesaj)
            uyari_satirlari.append(
                {
                    "urun_id": u["id"],
                    "urun_adi": u["ad"],
                    "mevcut_stok": u["stok"],
                    "kritik_sinir": u["kritik_stok"],
                    "eksik_adet_onerisi": max(0, (u["kritik_stok"] * 2) - u["stok"]),
                }
            )
    else:
        print("Kritik stokta urun bulunmuyor.")

    # 2. Excel raporu oluşturma (çok sekmeli: Urunler, Kritik_Stok, Satislar, Musteriler)
    zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_yolu = RAPOR_DIR / f"isletme_raporu_{zaman_damgasi}.xlsx"

    with pd.ExcelWriter(excel_yolu, engine="openpyxl") as writer:
        pd.DataFrame(urunler).to_excel(writer, sheet_name="Urunler", index=False)
        pd.DataFrame(uyari_satirlari).to_excel(writer, sheet_name="Kritik_Stok", index=False)
        pd.DataFrame(satislar).to_excel(writer, sheet_name="Satislar", index=False)
        pd.DataFrame(musteriler).to_excel(writer, sheet_name="Musteriler", index=False)

    print(f"Excel raporu olusturuldu: {excel_yolu}")
    return excel_yolu


if __name__ == "__main__":
    rpa_calistir()