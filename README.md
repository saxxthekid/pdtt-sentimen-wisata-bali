# Sistem Analisis Sentimen Ulasan Wisata Bali (PDTT Kasus 1)
Alur: input ulasan -> preprocessing -> TF-IDF -> model ML -> MongoDB -> FastAPI -> web + dashboard.

## Menjalankan
1. `pip install -r requirements.txt`
2. Data: ganti `data/ulasan_wisata_bali.csv` dengan ulasan ASLI (kolom: id,objek,kabupaten,tanggal,rating,ulasan,sentimen).
   Untuk mencoba saja: `python make_sample_data.py` (data sintetis, bukan untuk dikumpulkan).
3. `python train.py` -> hasil di `docs/` dan `models/sentiment.joblib`
4. Set MongoDB (jangan commit): Windows `set MONGO_URI=mongodb+srv://USER:PASS@cluster0.xxxx.mongodb.net/`  Mac/Linux `export MONGO_URI=...`
5. `python seed.py` (muat data awal)
6. `uvicorn app.main:app --reload` lalu buka http://localhost:8000 (form) , /dashboard.html , /docs (Swagger)

## Endpoint
POST /api/predict | GET /api/reviews | GET /api/stats | GET /api/recommendations | GET /health
