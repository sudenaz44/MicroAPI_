# Maltepe Bilgisayar & Donanım A.Ş. — MikroFly ERP Entegrasyonu

Python (Streamlit) tabanlı yönetim panelini, Node.js (Express) REST API köprüsü üzerinden SQL Server (`MikroDesktop_SU`) ve **MikroFly 17.08b** ERP sistemine uçtan uca bağlayan entegrasyon projesi.

## Mimari Akış
`Streamlit Panel (:8501)` ➔ `Node.js / Express API (:3000)` ➔ `SQL Server (MikroDesktop_SU)` ➔ `MikroFly 17.08b (031110)`

## Özellikler
- **Stok & Cari Kart Yönetimi:** Arayüz üzerinden MikroFly `STOKLAR` ve `CARI_HESAPLAR` tablolarına `NEWID()` ile yeni kart açma ve mevcut kayıtları listeleme.
- **Otomatik Evrak Sıra Numarası:** `MBD` serisi için SQL Server üzerinden `MAX(sip_evrakno_sira) + 1` mantığıyla otomatik sıra üretimi.
- **Sipariş & KDV Hesaplama:** Miktar ve birim fiyat üzerinden net tutar ve `%20` KDV hesaplayarak `SIPARISLER` (`sip_fileid = 21`, `sip_vergi_pntr = 4`, `sip_birim_pntr = 1`) tablosuna aktarım.
- **Anlık ERP Senkronizasyonu:** Gönderilen siparişlerin MikroFly **Normal Alınan Sipariş Fişi (031110)** ekranına ve **Evrak Bilgileri** listesine doğrudan yansıması.

## Teknoloji Yığını
- **Arayüz:** Python, Streamlit, Pandas, Requests, SQLite
- **API Köprüsü:** Node.js, Express, `mssql`, `msnodesqlv8` (ODBC Driver 17, Windows Authentication)
- **Veritabanı & ERP:** Microsoft SQL Server (`MikroDesktop_SU`), MikroFly 17.08b

## Klasör Yapısı
- `Mini_Isletme_Otomasyonu/` — Streamlit arayüzü (`01_ERP/app.py`), yerel SQLite veritabanı yapısı ve otomasyon modülleri
- `maltepe-mikro-api/` — Node.js Express API servisi (`index.js`) ve bağımlılık tanımı (`package.json`)
- `SQLQuery2.sql` — MikroFly `STOKLAR`, `CARI_HESAPLAR` ve `SIPARISLER` tabloları için kontrol sorguları