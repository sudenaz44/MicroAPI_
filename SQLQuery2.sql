SELECT * FROM STOKLAR

SELECT * FROM CARI_HESAPLAR

SELECT * FROM SIPARISLER
SUSU
susu63

localhost

1. Stok açýlcak ya da açýk stoklar okunucak
2. cari açýlcak ya da açýk cariler okunacak
3. açýlan stoða ve cariye sipariþ girilecek.



SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN ('STOKLAR', 'CARI_HESAPLAR', 'SIPARISLER')
ORDER BY TABLE_NAME, ORDINAL_POSITION;

SELECT * FROM CARI_HESAPLAR WHERE cari_kod = 'SERHAN'


SELECT TOP; 5 * FROM STOKLAR
SELECT TOP 5 * FROM CARI_HESAPLAR;
SELECT TOP 5 * FROM SIPARISLER;

SELECT TOP 2 * FROM SIPARISLER;

SELECT * FROM SIPARISLER



SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'SIPARISLER'
  AND (COLUMN_NAME LIKE '%fiyat%' OR COLUMN_NAME LIKE '%tutar%' OR COLUMN_NAME LIKE '%miktar%' OR COLUMN_NAME LIKE '%vergi%');

  SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'SIPARISLER' AND IS_NULLABLE = 'NO';


SELECT TOP 5
  sip_evrakno_seri,
  sip_evrakno_sira,
  sip_musteri_kod,
  sip_stok_kod,
  sip_miktar,
  sip_b_fiyat,
  sip_tutar,
  sip_vergi,
  sip_vergi_pntr,
  sip_create_date
FROM SIPARISLER
ORDER BY sip_create_date DESC;


SELECT *
FROM SIPARISLER
WHERE sip_evrakno_sira IN (1, 2);




SELECT TOP 10
    sip_Guid,
    sip_evrakno_seri,
    sip_evrakno_sira,
    sip_satirno,
    sip_musteri_kod,
    sip_stok_kod,
    sip_miktar,
    sip_b_fiyat,
    sip_tutar,
    sip_vergi,
    sip_vergi_pntr,
    sip_birim_pntr,
    sip_fileid,
    sip_create_date
FROM SIPARISLER
ORDER BY sip_create_date DESC;

DELETE FROM SIPARISLER
WHERE sip_Guid = 'DD871151-4AA0-4C8D-B357-E4026FBFFC1E';