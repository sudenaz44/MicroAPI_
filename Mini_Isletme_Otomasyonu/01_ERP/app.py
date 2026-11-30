from importlib import import_module
from pathlib import Path
import sys
import time
import pandas as pd
import requests
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

db_mod = import_module("04_VeriTabani.db")
servisler = import_module("04_VeriTabani.servisler")

db_mod.init_db()

st.set_page_config(page_title="Mini Isletme ERP", layout="wide")
st.title("Mini Isletme Otomasyonu — ERP Paneli")

API_BASE = "http://localhost:3000"
BILDIRIM_SURESI_SN = 8.0


def bildirim_kaydet(mesaj: str, tur: str = "success") -> None:
    st.session_state["mikro_bildirim"] = {
        "mesaj": mesaj,
        "tur": tur,
        "zaman": time.time(),
    }


def bildirim_goster() -> None:
    veri = st.session_state.get("mikro_bildirim")
    if not veri:
        return
    if time.time() - veri["zaman"] <= BILDIRIM_SURESI_SN:
        if veri["tur"] == "error":
            st.error(veri["mesaj"])
        else:
            st.success(veri["mesaj"])
    else:
        st.session_state.pop("mikro_bildirim", None)


# Üst özet metrikler
urunler = servisler.urun_listele()
musteriler = servisler.musteri_listele()
satislar = servisler.satis_listele()
kritik = servisler.kritik_stok_listele()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Toplam Urun", len(urunler))
c2.metric("Musteri Sayisi", len(musteriler))
c3.metric("Toplam Satis Adedi", len(satislar))
c4.metric("Kritik Stok Uyarisi", len(kritik))

if kritik:
    st.warning(
        "Kritik stok seviyesindeki urunler: "
        + ", ".join([f"{u['ad']} (Stok: {u['stok']} / Sinir: {u['kritik_stok']})" for u in kritik])
    )

sekme1, sekme2, sekme3, sekme4 = st.tabs(["Urun & Stok", "Musteriler", "Siparis & Satis", "Satis Raporu"])

# --- SEKME 1: ÜRÜN & STOK ---
with sekme1:
    col_sol, col_sag = st.columns([1, 2])

    with col_sol:
        st.subheader("Yeni Urun Ekle")
        with st.form("urun_ekle_form", clear_on_submit=True):
            ad = st.text_input("Urun Adi")
            stok = st.number_input("Baslangic Stogu", min_value=0, step=1, value=10)
            fiyat = st.number_input("Birim Fiyat (TL)", min_value=0.01, step=1.0, value=100.0)
            kritik_stok = st.number_input("Kritik Stok Siniri", min_value=0, step=1, value=5)
            kaydet = st.form_submit_button("Urunu Kaydet")
            if kaydet:
                try:
                    servisler.urun_ekle(ad, int(stok), float(fiyat), int(kritik_stok))
                    st.success("Urun eklendi.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

        st.subheader("Stok Guncelle")
        if urunler:
            urun_secim = {f"{u['id']} - {u['ad']} (Mevcut: {u['stok']})": u for u in urunler}
            secili_etiket = st.selectbox("Urun Sec", list(urun_secim.keys()))
            secili_urun = urun_secim[secili_etiket]
            yeni_stok = st.number_input("Yeni Stok Adedi", min_value=0, step=1, value=int(secili_urun["stok"]))
            if st.button("Stogu Guncelle"):
                try:
                    servisler.stok_guncelle(secili_urun["id"], int(yeni_stok))
                    st.success("Stok guncellendi.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    with col_sag:
        st.subheader("Mevcut Urunler")
        if urunler:
            st.dataframe(pd.DataFrame(urunler), width="stretch")
        else:
            st.info("Henuz urun yok.")

# --- SEKME 2: MÜŞTERİLER ---
with sekme2:
    col_m1, col_m2 = st.columns([1, 2])
    with col_m1:
        st.subheader("Yeni Musteri Kaydi")
        with st.form("musteri_form", clear_on_submit=True):
            m_ad = st.text_input("Musteri / Isletme Adi")
            m_iletisim = st.text_input("Telefon veya E-posta")
            m_kaydet = st.form_submit_button("Musteriyi Kaydet")
            if m_kaydet:
                try:
                    servisler.musteri_ekle(m_ad, m_iletisim)
                    st.success("Musteri kaydedildi.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    with col_m2:
        st.subheader("Kayitli Musteriler")
        if musteriler:
            st.dataframe(pd.DataFrame(musteriler), width="stretch")
        else:
            st.info("Henuz musteri yok.")

# --- SEKME 3: SİPARİŞ & SATIŞ ---
with sekme3:
    if urunler and musteriler:
        m_map = {f"{m['id']} - {m['ad']}": m["id"] for m in musteriler}
        u_map = {f"{u['id']} - {u['ad']} (Stok: {u['stok']}, {u['fiyat']} TL)": u["id"] for u in urunler}

        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.subheader("Siparis Olustur (Yerel DB)")
            with st.form("siparis_form", clear_on_submit=True):
                s_musteri = st.selectbox("Musteri", list(m_map.keys()), key="sip_m")
                s_urun = st.selectbox("Urun", list(u_map.keys()), key="sip_u")
                s_adet = st.number_input("Adet", min_value=1, step=1, value=1, key="sip_a")
                if st.form_submit_button("Siparis Ac"):
                    try:
                        servisler.siparis_olustur(m_map[s_musteri], u_map[s_urun], int(s_adet))
                        st.success("Siparis olusturuldu.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))

        with col_s2:
            st.subheader("Satis Yap (Stoktan Duser)")
            with st.form("satis_form", clear_on_submit=True):
                sat_musteri = st.selectbox("Musteri", list(m_map.keys()), key="sat_m")
                sat_urun = st.selectbox("Urun", list(u_map.keys()), key="sat_u")
                sat_adet = st.number_input("Adet", min_value=1, step=1, value=1, key="sat_a")
                if st.form_submit_button("Satisi Tamamla"):
                    try:
                        kayit = servisler.satis_yap(m_map[sat_musteri], u_map[sat_urun], int(sat_adet))
                        st.success(f"Satis tamamlandi! Tutar: {kayit['toplam_tutar']} TL")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
    else:
        st.info("Siparis veya satis icin once en az 1 urun ve 1 musteri olmali.")

    st.divider()
    st.subheader("Maltepe Bilgisayar & Donanim A.S. — MikroFly Entegrasyonu (MBD)")
    bildirim_goster()

    try:
        r_cariler = requests.get(f"{API_BASE}/api/cariler", timeout=4)
        r_stoklar = requests.get(f"{API_BASE}/api/stoklar", timeout=4)
        r_sira = requests.get(f"{API_BASE}/api/sonraki-sira/MBD", timeout=4)

        mikro_cariler = r_cariler.json().get("data", []) if r_cariler.ok else []
        mikro_stoklar = r_stoklar.json().get("data", []) if r_stoklar.ok else []
        sonraki_sira = r_sira.json().get("sonraki_sira", 1) if r_sira.ok else 1

        cari_secim = {}
        for c in mikro_cariler:
            kod = (c.get("cari_kod") or "").strip()
            unvan = (c.get("cari_unvan2") or c.get("cari_unvan1") or "").strip()
            if kod and kod != "SU":
                cari_secim[f"{kod} - {unvan}"] = kod

        stok_secim = {}
        for s in mikro_stoklar:
            kod = (s.get("sto_kod") or "").strip()
            isim = (s.get("sto_isim") or "").strip()
            if kod and isim:
                stok_secim[f"{kod} - {isim}"] = kod

        cari_etiketler = list(cari_secim.keys())
        stok_etiketler = list(stok_secim.keys())

        col_k1, col_k2 = st.columns(2)

        with col_k1:
            st.markdown("**1. Yeni Mikro Stok Karti Ac**")
            with st.form("mikro_stok_form", clear_on_submit=True):
                y_sto_kod = st.text_input("Stok Kodu", placeholder="KLV-005")
                y_sto_isim = st.text_input("Stok Adi", placeholder="Oyuncu Mouse")
                if st.form_submit_button("Stok Karti Ac"):
                    if not y_sto_kod.strip() or not y_sto_isim.strip():
                        bildirim_kaydet("Stok Kodu ve Stok Adi bos birakilamaz.", "error")
                    else:
                        resp_s = requests.post(
                            f"{API_BASE}/api/stoklar",
                            json={"sto_kod": y_sto_kod.strip(), "sto_isim": y_sto_isim.strip()},
                            timeout=5,
                        )
                        veri_s = resp_s.json()
                        if resp_s.status_code == 201 and veri_s.get("basarili"):
                            bildirim_kaydet(f"Stok karti acildi: {y_sto_kod.strip()} - {y_sto_isim.strip()}", "success")
                        else:
                            bildirim_kaydet(veri_s.get("hata", "Stok acilamadi."), "error")
                    st.rerun()

        with col_k2:
            st.markdown("**2. Yeni Mikro Cari Kart Ac**")
            with st.form("mikro_cari_form", clear_on_submit=True):
                y_cari_kod = st.text_input("Cari Kodu", placeholder="C-007")
                y_cari_unvan = st.text_input("Cari Unvan", placeholder="Kartal Yazilim A.S.")
                if st.form_submit_button("Cari Kart Ac"):
                    if not y_cari_kod.strip() or not y_cari_unvan.strip():
                        bildirim_kaydet("Cari Kodu ve Cari Unvan bos birakilamaz.", "error")
                    else:
                        resp_c = requests.post(
                            f"{API_BASE}/api/cariler",
                            json={
                                "cari_kod": y_cari_kod.strip(),
                                "cari_unvan1": y_cari_unvan.strip(),
                                "cari_unvan2": y_cari_unvan.strip(),
                            },
                            timeout=5,
                        )
                        veri_c = resp_c.json()
                        if resp_c.status_code == 201 and veri_c.get("basarili"):
                            bildirim_kaydet(f"Cari kart acildi: {y_cari_kod.strip()} - {y_cari_unvan.strip()}", "success")
                        else:
                            bildirim_kaydet(veri_c.get("hata", "Cari acilamadi."), "error")
                    st.rerun()

        st.markdown(f"**3. MikroFly Siparis Girisi (Otomatik Evrak Sira No: `MBD / {sonraki_sira}`)**")
        if cari_etiketler and stok_etiketler:
            with st.form("mikro_siparis_form", clear_on_submit=True):
                mk_cari = st.selectbox("Mikro Cari Hesap", cari_etiketler, key="mk_sip_cari")
                mk_stok = st.selectbox("Mikro Stok Karti", stok_etiketler, key="mk_sip_stok")
                c_m1, c_m2 = st.columns(2)
                mk_adet = c_m1.number_input("Adet", min_value=1, step=1, value=2, key="mk_sip_adet")
                mk_fiyat = c_m2.number_input("Birim Fiyat (TL)", min_value=1.0, step=100.0, value=25000.0, key="mk_sip_fiyat")

                if st.form_submit_button("MikroFly'a Siparis Gonder"):
                    payload = {
                        "musteri_kod": cari_secim[mk_cari],
                        "stok_kod": stok_secim[mk_stok],
                        "miktar": int(mk_adet),
                        "birim_fiyat": float(mk_fiyat),
                        "evrak_seri": "MBD",
                        "satir_no": 0,
                    }
                    resp_o = requests.post(f"{API_BASE}/api/siparisler", json=payload, timeout=5)
                    sonuc = resp_o.json()
                    if resp_o.status_code == 201 and sonuc.get("basarili"):
                        bildirim_kaydet(
                            f"MikroFly'a kaydedildi! Evrak: MBD / {sonuc['siparis']['evrak_sira']} | "
                            f"Net: {sonuc['siparis']['net_tutar']} TL | KDV (%20): {sonuc['siparis']['kdv_20']} TL",
                            "success",
                        )
                    else:
                        bildirim_kaydet(sonuc.get("hata", "MikroFly siparis kaydi basarisiz."), "error")
                    st.rerun()
        else:
            st.info("Siparis gondermek icin en az 1 cari ve 1 stok karti gerekli.")

    except Exception as e:
        st.warning(f"Node.js API (localhost:3000) baglantisi kontrol edilsin: {e}")

# --- SEKME 4: SATIŞ RAPORU ---
with sekme4:
    st.subheader("Gerceklesen Satislar")
    if satislar:
        df_satis = pd.DataFrame(satislar)
        st.metric("Toplam Ciro (TL)", f"{df_satis['toplam_tutar'].sum():.2f}")
        st.dataframe(df_satis, width="stretch")
    else:
        st.info("Henuz tamamlanmis satis kaydi yok.")