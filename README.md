Sistem Analisis Sentimen Ulasan Wisata Bali (PDTT Kasus 1)
Alur: input ulasan -> preprocessing -> TF-IDF -> model ML -> MongoDB -> FastAPI -> web + dashboard.
Menjalankan
`pip install -r requirements.txt`
Data: ganti `data/ulasan_wisata_bali.csv` dengan ulasan ASLI (kolom: id,objek,kabupaten,tanggal,rating,ulasan,sentimen).
Untuk mencoba saja: `python make_sample_data.py` (data sintetis, bukan untuk dikumpulkan).
`python train.py` -> hasil di `docs/` dan `models/sentiment.joblib`
Set MongoDB (jangan commit): Windows `set MONGO_URI=mongodb+srv://USER:PASS@cluster0.xxxx.mongodb.net/`  Mac/Linux `export MONGO_URI=...`
`python seed.py` (muat data awal)
`uvicorn app.main:app --reload` lalu buka http://localhost:8000 (form) , /dashboard.html , /docs (Swagger)
Endpoint
POST /api/predict | GET /api/reviews | GET /api/stats | GET /api/recommendations | GET /health
Hasil training (folder docs/)
hasil_preprocessing.csv (sebelum-sesudah), hasil_model.csv (perbandingan model), confusion_matrix.txt,
hasil_tuning.csv (GridSearchCV), analisis_kesalahan.csv (ulasan uji yang salah diprediksi).
Periksa data baru dengan: python check_data.py FILE.csv
