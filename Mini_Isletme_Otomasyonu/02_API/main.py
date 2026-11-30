from importlib import import_module
from pathlib import Path
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

db_mod = import_module("04_VeriTabani.db")
servisler = import_module("04_VeriTabani.servisler")

app = FastAPI(title="Mini Isletme Otomasyonu API", version="1.0.0")


@app.on_event("startup")
def on_startup():
    db_mod.init_db()


# --- İstek (Request) Modelleri ---
class UrunCreate(BaseModel):
    ad: str = Field(..., min_length=1)
    stok: int = Field(0, ge=0)
    fiyat: float = Field(..., gt=0)
    kritik_stok: int = Field(5, ge=0)


class MusteriCreate(BaseModel):
    ad: str = Field(..., min_length=1)
    iletisim: str | None = None


class SiparisCreate(BaseModel):
    musteri_id: int = Field(..., gt=0)
    urun_id: int = Field(..., gt=0)
    adet: int = Field(..., gt=0)


class SatisCreate(BaseModel):
    musteri_id: int = Field(..., gt=0)
    urun_id: int = Field(..., gt=0)
    adet: int = Field(..., gt=0)
    siparis_id: int | None = None


# --- GET Uçları (Veri Okuma) ---
@app.get("/")
def kok_durum():
    return {"durum": "aktif", "mesaj": "Mini Isletme API calisiyor"}


@app.get("/urunler")
def get_urunler():
    return servisler.urun_listele()


@app.get("/kritik-stok")
def get_kritik_stok():
    return servisler.kritik_stok_listele()


@app.get("/musteriler")
def get_musteriler():
    return servisler.musteri_listele()


@app.get("/satislar")
def get_satislar():
    return servisler.satis_listele()


# --- POST Uçları (Veri Ekleme / İşlem Yapma) ---
@app.post("/urunler", status_code=201)
def post_urun(veri: UrunCreate):
    try:
        return servisler.urun_ekle(veri.ad, veri.stok, veri.fiyat, veri.kritik_stok)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/musteriler", status_code=201)
def post_musteri(veri: MusteriCreate):
    return servisler.musteri_ekle(veri.ad, veri.iletisim)


@app.post("/siparisler", status_code=201)
def post_siparis(veri: SiparisCreate):
    try:
        return servisler.siparis_olustur(veri.musteri_id, veri.urun_id, veri.adet)
    except (ValueError, LookupError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/satislar", status_code=201)
def post_satis(veri: SatisCreate):
    try:
        return servisler.satis_yap(veri.musteri_id, veri.urun_id, veri.adet, veri.siparis_id)
    except (ValueError, LookupError) as e:
        raise HTTPException(status_code=400, detail=str(e))