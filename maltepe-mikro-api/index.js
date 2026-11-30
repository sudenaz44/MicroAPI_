const express = require('express');
const sql = require('mssql/msnodesqlv8');

const app = express();
const PORT = 3000;

app.use(express.json());

const dbConfig = {
  connectionString: 'Driver={ODBC Driver 17 for SQL Server};Server=localhost;Database=MikroDesktop_SU;Trusted_Connection=yes;'
};

// Ana test ucu
app.get('/', (req, res) => {
  res.send('Maltepe Bilgisayar & Donanim A.S. - Mikro ERP API Calisiyor!');
});

// Cari listesini getiren GET endpoint'i
app.get('/api/cariler', async (req, res) => {
  try {
    const pool = await sql.connect(dbConfig);
    const result = await pool.request().query('SELECT TOP 20 cari_kod, cari_unvan1, cari_unvan2 FROM CARI_HESAPLAR');
    await pool.close();
    res.json({
      basarili: true,
      adet: result.recordset.length,
      data: result.recordset
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Yeni cari kart acan POST endpoint'i
app.post('/api/cariler', async (req, res) => {
  try {
    const { cari_kod, cari_unvan1, cari_unvan2 = '' } = req.body;
    if (!cari_kod || !cari_unvan1) {
      return res.status(400).json({
        basarili: false,
        hata: 'cari_kod ve cari_unvan1 zorunludur.'
      });
    }

    const pool = await sql.connect(dbConfig);
    await pool.request()
      .input('cari_kod', sql.VarChar, cari_kod.trim())
      .input('cari_unvan1', sql.VarChar, cari_unvan1.trim())
      .input('cari_unvan2', sql.VarChar, cari_unvan2.trim())
      .query(`
        INSERT INTO CARI_HESAPLAR (
          cari_Guid,
          cari_DBCno,
          cari_create_user,
          cari_create_date,
          cari_lastup_user,
          cari_lastup_date,
          cari_kod,
          cari_unvan1,
          cari_unvan2
        )
        VALUES (
          NEWID(),
          0,
          1,
          GETDATE(),
          1,
          GETDATE(),
          @cari_kod,
          @cari_unvan1,
          @cari_unvan2
        )
      `);
    await pool.close();

    res.status(201).json({
      basarili: true,
      mesaj: 'Yeni cari kart MikroFly CARI_HESAPLAR tablosuna eklendi.',
      cari: {
        cari_kod: cari_kod.trim(),
        cari_unvan1: cari_unvan1.trim(),
        cari_unvan2: cari_unvan2.trim()
      }
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Stok listesini getiren GET endpoint'i
app.get('/api/stoklar', async (req, res) => {
  try {
    const pool = await sql.connect(dbConfig);
    const result = await pool.request().query('SELECT TOP 20 sto_kod, sto_isim FROM STOKLAR');
    await pool.close();
    res.json({
      basarili: true,
      adet: result.recordset.length,
      data: result.recordset
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Yeni stok karti acan POST endpoint'i
app.post('/api/stoklar', async (req, res) => {
  try {
    const { sto_kod, sto_isim, birim = 'ADET' } = req.body;
    if (!sto_kod || !sto_isim) {
      return res.status(400).json({
        basarili: false,
        hata: 'sto_kod ve sto_isim zorunludur.'
      });
    }

    const pool = await sql.connect(dbConfig);
    await pool.request()
      .input('sto_kod', sql.VarChar, sto_kod.trim())
      .input('sto_isim', sql.VarChar, sto_isim.trim())
      .input('birim', sql.VarChar, birim.trim())
      .query(`
        INSERT INTO STOKLAR (
          sto_Guid,
          sto_DBCno,
          sto_create_user,
          sto_create_date,
          sto_lastup_user,
          sto_lastup_date,
          sto_kod,
          sto_isim,
          sto_birim1_ad
        )
        VALUES (
          NEWID(),
          0,
          1,
          GETDATE(),
          1,
          GETDATE(),
          @sto_kod,
          @sto_isim,
          @birim
        )
      `);
    await pool.close();

    res.status(201).json({
      basarili: true,
      mesaj: 'Yeni stok karti MikroFly STOKLAR tablosuna eklendi.',
      stok: {
        sto_kod: sto_kod.trim(),
        sto_isim: sto_isim.trim(),
        birim: birim.trim()
      }
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Belirli evrak serisi icin bir sonraki sira numarasini dondurur
app.get('/api/sonraki-sira/:seri', async (req, res) => {
  try {
    const seri = (req.params.seri || 'MBD').trim();
    const pool = await sql.connect(dbConfig);
    const result = await pool.request()
      .input('seri', sql.VarChar, seri)
      .query(`
        SELECT ISNULL(MAX(sip_evrakno_sira), 0) + 1 AS sonraki_sira
        FROM SIPARISLER
        WHERE ISNULL(sip_evrakno_seri, '') = @seri
      `);
    await pool.close();

    res.json({
      basarili: true,
      evrak_seri: seri,
      sonraki_sira: result.recordset[0].sonraki_sira
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Yeni siparis ekleyen POST endpoint'i (Maltepe Bilgisayar & Donanim A.S. - MBD)
app.post('/api/siparisler', async (req, res) => {
  try {
    const {
      musteri_kod,
      stok_kod,
      miktar,
      birim_fiyat,
      evrak_seri = 'MBD',
      evrak_sira,
      satir_no = 0
    } = req.body;

    if (!musteri_kod || !stok_kod || !miktar || !birim_fiyat) {
      return res.status(400).json({
        basarili: false,
        hata: 'musteri_kod, stok_kod, miktar ve birim_fiyat zorunludur.'
      });
    }

    const netTutar = Number(miktar) * Number(birim_fiyat);
    const kdvOrani = 0.20;
    const vergiTutari = Number((netTutar * kdvOrani).toFixed(2));

    const pool = await sql.connect(dbConfig);

    let kesinSira = Number(evrak_sira);
    if (!kesinSira) {
      const siraRes = await pool.request()
        .input('seri', sql.VarChar, evrak_seri)
        .query(`
          SELECT ISNULL(MAX(sip_evrakno_sira), 0) + 1 AS sonraki_sira
          FROM SIPARISLER
          WHERE ISNULL(sip_evrakno_seri, '') = @seri
        `);
      kesinSira = siraRes.recordset[0].sonraki_sira;
    }

    const request = pool.request();
    request.input('musteri_kod', sql.VarChar, musteri_kod);
    request.input('stok_kod', sql.VarChar, stok_kod);
    request.input('miktar', sql.Float, Number(miktar));
    request.input('b_fiyat', sql.Float, Number(birim_fiyat));
    request.input('tutar', sql.Float, netTutar);
    request.input('vergi', sql.Float, vergiTutari);
    request.input('evrak_seri', sql.VarChar, evrak_seri);
    request.input('evrak_sira', sql.Int, Number(kesinSira));
    request.input('satir_no', sql.Int, Number(satir_no));

    await request.query(`
      INSERT INTO SIPARISLER (
        sip_Guid,
        sip_DBCno,
        sip_fileid,
        sip_create_user,
        sip_create_date,
        sip_lastup_user,
        sip_lastup_date,
        sip_MainProgramNo,
        sip_VersionNo,
        sip_MenuNo,
        sip_firmano,
        sip_subeno,
        sip_tarih,
        sip_teslim_tarih,
        sip_belge_tarih,
        sip_tip,
        sip_cins,
        sip_evrakno_seri,
        sip_evrakno_sira,
        sip_satirno,
        sip_musteri_kod,
        sip_stok_kod,
        sip_b_fiyat,
        sip_miktar,
        sip_birim_pntr,
        sip_teslim_miktar,
        sip_tutar,
        sip_vergi_pntr,
        sip_vergi,
        sip_cagrilabilir_fl,
        sip_prosip_uid,
        sip_iskonto1,
        sip_iskonto2,
        sip_iskonto3,
        sip_iskonto4,
        sip_iskonto5,
        sip_iskonto6,
        sip_masraf1,
        sip_masraf2,
        sip_masraf3,
        sip_masraf4
      )
      VALUES (
        NEWID(),
        0,
        21,
        1,
        GETDATE(),
        1,
        GETDATE(),
        1,
        '17.08b',
        31110,
        0,
        0,
        CAST(GETDATE() AS DATE),
        CAST(GETDATE() AS DATE),
        CAST(GETDATE() AS DATE),
        0,
        0,
        @evrak_seri,
        @evrak_sira,
        @satir_no,
        @musteri_kod,
        @stok_kod,
        @b_fiyat,
        @miktar,
        1,
        0,
        @tutar,
        4,
        @vergi,
        1,
        '00000000-0000-0000-0000-000000000000',
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      )
    `);

    await pool.close();

    res.status(201).json({
      basarili: true,
      mesaj: 'Maltepe Bilgisayar siparisi SIPARISLER tablosuna eklendi.',
      siparis: {
        evrak_seri,
        evrak_sira: Number(kesinSira),
        satir_no: Number(satir_no),
        musteri_kod,
        stok_kod,
        miktar: Number(miktar),
        birim_fiyat: Number(birim_fiyat),
        net_tutar: netTutar,
        kdv_20: vergiTutari,
        vergi_pntr: 4
      }
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

// Siparisleri listeleyen GET endpoint'i
app.get('/api/siparisler', async (req, res) => {
  try {
    const pool = await sql.connect(dbConfig);
    const result = await pool.request().query(`
      SELECT TOP 20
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
        sip_tarih
      FROM SIPARISLER
      ORDER BY sip_create_date DESC
    `);
    await pool.close();

    res.json({
      basarili: true,
      adet: result.recordset.length,
      data: result.recordset
    });
  } catch (err) {
    res.status(500).json({
      basarili: false,
      hata: err.message
    });
  }
});

app.listen(PORT, () => {
  console.log(`API sunucusu http://localhost:${PORT} adresinde ayakta`);
});