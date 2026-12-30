# Sentimen Wisata Bali

Aplikasi web untuk menganalisis sentimen ulasan wisatawan terhadap objek wisata di Bali (Kasus 1, mata kuliah Pengolahan Data Tidak Terstruktur). Sistem membaca ulasan, memprediksi sentimennya (positif, netral, negatif), mengenali aspek keluhan (kebersihan, harga, akses, parkir), menyimpan hasilnya di MongoDB, lalu menampilkan dashboard yang membantu Dinas Pariwisata menentukan objek wisata yang perlu dievaluasi.

**Kelompok:** 12, kelas VA233, Program Studi Sistem Informasi, ITB STIKOM Bali

**Video demo:** akan ditambahkan

## Alur sistem

```
Input ulasan (form web) -> Preprocessing -> TF-IDF -> Model ML -> MongoDB -> REST API (FastAPI) -> Web + Dashboard
```

- **Preprocessing:** case folding, pembersihan, normalisasi slang, stopword (kata negasi dipertahankan), stemming (Sastrawi) bila terpilih.
- **Ekstraksi fitur:** TF-IDF (unigram dan bigram).
- **Model:** Naive Bayes, Linear SVM, dan Logistic Regression dibandingkan. Model dengan F1 macro terbaik disimpan ke `models/sentiment.joblib`.
- **Aspek keluhan:** kamus kata kunci pada ulasan yang diprediksi negatif.
- **Penyimpanan:** MongoDB Atlas, database `wisata_bali`, koleksi `reviews` dan `predictions`.
- **Antarmuka:** halaman prediksi dan dashboard interaktif (filter, peta Bali, donat, tren, word cloud, rekomendasi).

## Teknologi

| Komponen | Pilihan |
|---|---|
| Bahasa | Python 3.10 atau lebih baru |
| Pembelajaran mesin | scikit-learn, pandas, Sastrawi |
| Basis data | MongoDB Atlas (NoSQL) lewat pymongo |
| API | FastAPI + Uvicorn (middleware log, validasi Pydantic, API key) |
| Antarmuka | HTML, CSS, JavaScript, Chart.js |
| Pelatihan dan eksperimen | Google Colab (`notebooks/`) |

## Struktur folder

```
app/
  main.py            API (FastAPI), middleware, agregasi MongoDB
  db.py              koneksi MongoDB (membaca variabel MONGO_URI)
  ml.py              preprocessing, prediksi, deteksi aspek
  static/            index.html, dashboard.html, style.css, interaktif.css, hero.js, img/
data/                ulasan_wisata_bali.csv (data ulasan berlabel)
docs/                hasil evaluasi (CSV), panduan, rencana pemeliharaan
models/              sentiment.joblib (hasil train.py)
notebooks/           01_analisis_sentimen_wisata_bali.ipynb
train.py             melatih dan membandingkan model, tuning, analisis kesalahan
seed.py              memuat data awal ke MongoDB
check_data.py        memeriksa format dan kualitas CSV
make_sample_data.py  pembuat data contoh (hanya untuk uji coba)
requirements.txt     daftar library
```

## Cara menjalankan (Windows, PowerShell)

Prasyarat: Python, Git, akun MongoDB Atlas (paket gratis M0).

```powershell
# 1. Ambil proyek dan pasang library
git clone https://github.com/saxxthekid/pdtt-sentimen-wisata-bali.git
cd pdtt-sentimen-wisata-bali
python -m pip install -r requirements.txt

# 2. (Opsional) periksa data lalu latih model
python check_data.py data/ulasan_wisata_bali.csv
python train.py

# 3. Pasang kunci koneksi MongoDB (jangan di-commit)
$env:MONGO_URI="mongodb+srv://USERNAME:PASSWORD@NAMA-CLUSTER.xxxxx.mongodb.net/?retryWrites=true&w=majority"

# 4. Isi data awal ke MongoDB (menghapus lalu memuat ulang isi koleksi)
python seed.py

# 5. Jalankan server
python -m uvicorn app.main:app --reload
```

Buka di browser:

| Alamat | Isi |
|---|---|
| http://localhost:8000 | Form prediksi |
| http://localhost:8000/dashboard.html | Dashboard |
| http://localhost:8000/docs | Dokumentasi API (Swagger) |

Catatan:

- `MONGO_URI` hanya berlaku di terminal tempat perintahnya diketik. Ketik ulang di terminal baru.
- Atlas hanya menerima koneksi dari alamat IP yang terdaftar (Network Access).
- Di Mac atau Linux: pakai `python3` dan `export MONGO_URI="..."`.
- `seed.py` menghapus isi koleksi lalu memuat ulang dari CSV. Jangan dijalankan di database bersama tanpa sepengetahuan tim.
- Variabel opsional: `API_KEY` (bawaan `dev-key`, dipakai form di halaman web).
- Panduan harian dan panduan untuk anggota tim ada di folder `docs/`.

## Data

| Keterangan | Isi |
|---|---|
| Berkas | `data/ulasan_wisata_bali.csv` |
| Kolom | `id, objek, kabupaten, tanggal, rating, ulasan, sentimen` |
| Jumlah | 399 ulasan dari 5 objek wisata di 4 kabupaten (Badung, Gianyar, Karangasem, Tabanan) |
| Objek | Tanah Lot, Pantai Kuta, Ubud Monkey Forest, Pura Besakih, Danau Beratan |
| Label | positif 157, negatif 165, netral 77 |
| Sumber dan cara pengambilan | Ulasan wisatawan di Google Maps, disalin manual satu per satu oleh anggota kelompok ke spreadsheet tanpa alat pengambil data otomatis |
| Lisensi atau ketentuan | Persyaratan layanan Google Maps membatasi penyalinan konten kecuali diizinkan. Data hanya dipakai untuk keperluan akademik, bukan komersial. |
| Waktu pengambilan | 4 sampai 7 Desember 2026 |
| Privasi | Nama reviewer, foto, dan tautan profil tidak disimpan |

Keterbatasan data:

- Tanggal ulasan merupakan perkiraan dari keterangan waktu di sumber, sehingga tren hanya akurat sampai tingkat bulan.
- Ulasan dipilih sendiri oleh kelompok, jadi proporsi sentimen bukan gambaran kondisi sebenarnya dari objek wisata.
- Label diberikan oleh anggota kelompok dengan mempertimbangkan jumlah bintang dan isi ulasan. Pelabelan tidak dilakukan independen oleh dua orang, sehingga Cohen's kappa tidak dapat dihitung.

## Hasil model

Data dibagi 80:20 (`random_state=42`, stratifikasi per kelas). Data uji terdiri dari 80 ulasan.

| Model | Akurasi | Presisi (macro) | Recall (macro) | F1 (macro) |
|---|---|---|---|---|
| Naive Bayes | 0,650 | 0,436 | 0,533 | 0,479 |
| Linear SVM | 0,675 | 0,625 | 0,614 | 0,616 |
| Logistic Regression | 0,688 | 0,655 | 0,660 | 0,656 |

- Preprocessing terbaik: huruf kecil dan pembersihan (F1 macro 0,656). Stopword removal menurunkan skor (0,616).
- Tuning (GridSearchCV) tidak meningkatkan hasil pada data uji (F1 macro 0,615), sehingga model sebelum tuning dipakai.
- 25 dari 80 ulasan uji salah diprediksi. Kelas netral paling sulit dikenali.
- Angka dapat sedikit berbeda antar versi library. Hasil lengkap ada di `docs/` dan notebook.

## Endpoint API

| Metode | Path | Fungsi |
|---|---|---|
| POST | `/api/predict` | Memprediksi sentimen dan menyimpan ulasan serta hasilnya (butuh header `x-api-key`) |
| GET | `/api/reviews` | Daftar ulasan (`objek`, `limit`) |
| GET | `/api/stats` | Statistik dashboard: sentimen per objek, tren bulanan, aspek, kata keluhan |
| GET | `/api/recommendations` | Prioritas evaluasi per objek (`hari` = 90, 180, atau 365) |
| GET | `/api/insights` | Rata-rata bintang, panjang ulasan, kata per sentimen, ulasan terbaru |
| GET | `/health` | Pemeriksaan server |

Contoh permintaan:

```json
POST /api/predict   (header: x-api-key: dev-key)
{ "objek": "Tanah Lot", "kabupaten": "Tabanan", "ulasan": "Parkirnya mahal dan toilet kotor sekali" }
```

```json
{ "sentimen": "negatif", "skor": 0.745, "aspek": ["kebersihan", "harga"] }
```

Penanganan galat: input terlalu pendek atau tidak valid menghasilkan 422, API key salah 401, dan database tidak dapat dijangkau 503.

## MongoDB

| Koleksi | Isi |
|---|---|
| `reviews` | objek, kabupaten, ulasan, rating, tanggal, sumber |
| `predictions` | review_id (rujukan ke `reviews`), objek, kabupaten, tanggal, sentimen, skor, aspek, model, diprediksi_pada |

Pipeline agregasi dipakai untuk proporsi sentimen per objek, tren bulanan (`$dateToString`), aspek keluhan (`$unwind`), dan statistik rating (`$lookup` antar koleksi).

## Aturan rekomendasi

Dihitung dari persentase ulasan negatif pada rentang waktu yang dipilih (bawaan 3 bulan): Tinggi bila lebih dari 35% dan lebih dari 30 ulasan, Sedang bila 20% atau lebih, Rendah bila kurang dari 20%. Objek dengan kurang dari 10 ulasan pada rentang itu ditandai "data sedikit". Ambang ini adalah contoh yang dapat disesuaikan.

## Keamanan dan pemeliharaan

- Connection string dan password disimpan di variabel lingkungan, tidak di repositori.
- Kunci API pada form web hanya untuk demo. Untuk produksi sebaiknya memakai login atau proxy di sisi server.
- Rencana pemeliharaan (model drift, backup, keamanan, pemantauan, privasi) ada di `docs/RENCANA_PEMELIHARAAN.docx`.

## Anggota kelompok

| NIM | Nama | Peran |
|---|---|---|
| 240030102 | I Putu Sakti Adi Dharma | Backend (FastAPI, middleware, REST API), MongoDB, pelatihan dan tuning model, fitur interaktif dan tema dashboard, pemeriksa data, laporan |
| 240030279 | Ni Putu Siska Meitriani | Pengumpulan dan pelabelan data, dokumen pendukung, notebook, penulisan artikel |
| 240030278 | Ayu Arya Amellya Santika Putri | Antarmuka pengguna (UI) dan pembaruan README |

## Penggunaan alat bantu dan sumber

Kelompok menggunakan AI generatif (Claude) sebagai alat bantu dalam pengembangan kode, perancangan tampilan, dan penyusunan dokumen. Seluruh hasil dijalankan dan diuji oleh anggota kelompok, dan setiap anggota bertanggung jawab untuk menjelaskannya.

Font: Fraunces dan Plus Jakarta Sans (Google Fonts). Grafik: Chart.js.

Foto objek wisata: di ambil dari pinterest

Logo dibuat untuk proyek ini.
