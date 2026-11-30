# Mini İşletme Otomasyonu (ERP + API + RPA)

- `01_ERP/app.py`: Streamlit paneli (ürün/stok, müşteri, sipariş/satış, satış raporu).
- `02_API/main.py` & `02_API/api_test.py`: FastAPI uçları (`GET`/`POST`) ve test scripti.
- `03_RPA/rpa_otomasyon.py`: Kritik stok kontrolü ve çok sekmeli Excel raporu (`03_RPA/raporlar/`).
- `04_VeriTabani/db.py`, `04_VeriTabani/servisler.py`, `04_VeriTabani/mini_isletme.db`: SQLite tabloları ve iş kuralları.

## Çalıştırma (`.venv` aktifken)
- API: `uvicorn 02_API.main:app --reload`
- ERP: `streamlit run 01_ERP\app.py`
- RPA: `python 03_RPA\rpa_otomasyon.py` (veya Power Automate Desktop: `MiniIsletme_Rapor_Akisi`)