import requests

BASE_URL = "http://127.0.0.1:8000"

# 1. GET: Mevcut urunleri ve kritik stoklari cek
r_urun = requests.get(f"{BASE_URL}/urunler", timeout=5)
r_urun.raise_for_status()
print("GET /urunler -> Adet:", len(r_urun.json()))

r_kritik = requests.get(f"{BASE_URL}/kritik-stok", timeout=5)
r_kritik.raise_for_status()
print("GET /kritik-stok ->", [u["ad"] for u in r_kritik.json()])

# 2. POST: API uzerinden yeni musteri ekle
yeni_musteri = {"ad": "Maltepe Sahil Cafe", "iletisim": "5550998877"}
r_m_post = requests.post(f"{BASE_URL}/musteriler", json=yeni_musteri, timeout=5)
r_m_post.raise_for_status()
print("POST /musteriler ->", r_m_post.json())

# 3. POST: API uzerinden siparis olustur (musteri_id=1, urun_id=1, adet=2)
yeni_siparis = {"musteri_id": 1, "urun_id": 1, "adet": 2}
r_s_post = requests.post(f"{BASE_URL}/siparisler", json=yeni_siparis, timeout=5)
r_s_post.raise_for_status()
print("POST /siparisler ->", r_s_post.json())