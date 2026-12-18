# Panduan Harian: Menjalankan Proyek Setelah PC Dimatikan (Windows)

Proyek: Analisis Sentimen Ulasan Wisata Bali (PDTT Kasus 1)
Repositori: https://github.com/saxxthekid/pdtt-sentimen-wisata-bali

## 0. Yang hilang dan yang tersimpan saat PC dimatikan

| Hal | Setelah PC mati |
|---|---|
| Kode proyek di laptop | Tetap ada |
| Data di MongoDB Atlas | **Tetap ada** (tersimpan di cloud) |
| Kode di GitHub | Tetap ada |
| Variabel `MONGO_URI` di terminal | **Hilang**, harus dipasang lagi |
| Server `uvicorn` | **Mati**, harus dijalankan lagi |
| Library Python (`pip install`) | Tetap terpasang |

Jadi setiap hari kamu hanya perlu: **ambil perubahan terbaru, pasang `MONGO_URI`, jalankan server**. Tidak perlu menjalankan `seed.py` atau `train.py` lagi, kecuali dalam kasus di bagian 3.

## 1. Rutinitas mulai kerja (setiap hari)

**Langkah 1. Buka folder proyek yang benar**
1. Buka VS Code.
2. Pilih **File → Open Folder**, lalu pilih folder `pdtt-sentimen-wisata-bali` yang **langsung berisi** `train.py` (bukan folder di luarnya).
3. Buka terminal lewat **Terminal → New Terminal**. Pastikan jenisnya **powershell**.

Cek lokasi:
```
dir
```
Harus terlihat `train.py`, `seed.py`, `requirements.txt`, dan folder `app`.

**Langkah 2. Ambil perubahan terbaru dari GitHub**
```
git pull
```
Hasilnya:
- `Already up to date` : tidak ada perubahan baru.
- Daftar file berubah : temanmu sudah mengunggah sesuatu. Lanjut ke langkah 3, lalu lihat bagian 3 untuk menentukan apakah perlu menjalankan `train.py` atau `seed.py`.

**Langkah 3. Pasang library kalau `requirements.txt` berubah** (jarang)
```
python -m pip install -r requirements.txt
```
Aman dijalankan kapan saja.

**Langkah 4. Pasang `MONGO_URI`** (wajib tiap membuka terminal baru)

Cek dulu:
```
$env:MONGO_URI.Length
```
Kalau muncul angka (sekitar 116), lewati. Kalau kosong atau error, pasang dengan connection string milikmu (satu baris utuh, lengkap dengan tanda kutip):
```
$env:MONGO_URI="mongodb+srv://USERNAME:PASSWORD@pdttwisatabali.xxxxx.mongodb.net/?retryWrites=true&w=majority"
```
Setelah Enter tidak muncul apa-apa, itu normal.

Uji koneksi:
```
python -c "from app import db; db.client.admin.command('ping'); print('Terhubung ke MongoDB')"
```

**Langkah 5. Jalankan server**
```
python -m uvicorn app.main:app --reload
```
Tunggu sampai muncul `Application startup complete`.

**Langkah 6. Buka di browser biasa** (Chrome/Brave/Edge), lalu tekan `Ctrl+F5`:
- Form: http://localhost:8000
- Dashboard: http://localhost:8000/dashboard.html
- Uji API: http://localhost:8000/docs

## 2. Rutinitas selesai kerja

1. Hentikan server: tekan `Ctrl+C` di terminal tempat server berjalan.
2. Lihat apa yang kamu ubah:
```
git status
```
3. Kalau ada pekerjaan yang ingin disimpan ke GitHub:
```
git pull
git add .
git commit -m "tulis apa yang dikerjakan"
git push
```
Kalau `git push` ditolak (`rejected`), jalankan `git pull` lalu `git push` lagi.

4. Matikan PC. Data di MongoDB aman.

## 3. Kapan perlu menjalankan `train.py` dan `seed.py`?

| Situasi setelah `git pull` | Yang perlu dijalankan |
|---|---|
| Tidak ada yang berubah, atau hanya tampilan (`app/static/`) berubah | Tidak ada. Langsung jalankan server. |
| Hanya `app/main.py` berubah | Tidak ada. Jalankan ulang server. |
| **`data/ulasan_wisata_bali.csv` berubah** (data baru) | `python train.py` lalu `python seed.py` |
| `train.py` atau `app/ml.py` (preprocessing) berubah | `python train.py` lalu `python seed.py` |
| `models/sentiment.joblib` berubah | `python seed.py` (prediksi di MongoDB perlu diperbarui) |
| Cluster Atlas baru atau database kosong | `python seed.py` |

Urutannya selalu **`train.py` dulu**, baru **`seed.py`**, karena `seed.py` memakai model hasil `train.py`.

**Peringatan:** `seed.py` **menghapus** isi koleksi `reviews` dan `predictions` lalu memasukkan ulang dari CSV. Ulasan yang dimasukkan lewat form saat demo ikut terhapus. Jalankan hanya kalau memang perlu, dan jangan lakukan sesaat sebelum presentasi kalau kamu ingin mempertahankan data demo.

Setelah `train.py`, folder `docs/` dan `models/` berubah. Commit hasilnya kalau memang ingin dibagikan ke kelompok:
```
git add .
git commit -m "Melatih ulang model dengan data terbaru"
git push
```

## 4. Alur kalau temanmu menambah data

1. Teman mengunggah CSV baru ke GitHub.
2. Kamu: `git pull`
3. Kamu: `python -m pip install -r requirements.txt` (sekadar memastikan)
4. Kamu: pasang `MONGO_URI` (bagian 1 langkah 4)
5. Kamu: `python check_data.py data/ulasan_wisata_bali.csv` (memeriksa data)
6. Kamu: `python train.py`
7. Kamu: `python seed.py`
8. Kamu: jalankan server, lalu cek dashboard.

## 5. Kalau ada masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `git` / `python` tidak dikenali | VS Code belum di-restart setelah instalasi, atau PATH belum diatur | Tutup VS Code sepenuhnya, buka lagi. Cek `python --version` dan `git --version`. |
| `Could not open requirements file` | Terminal tidak di folder proyek | Cek dengan `dir`, buka folder yang benar lewat File → Open Folder. |
| `Authentication failed` | Password salah atau mengandung simbol | Buat password baru (huruf dan angka saja) di Atlas: Database Access → Edit → Edit Password. |
| `ServerSelectionTimeoutError` | IP berubah (pindah Wi-Fi atau pakai VPN), atau internet mati | Di Atlas: Network Access → Add IP Address → Add Current IP Address. |
| Dashboard menulis "Data belum bisa dimuat" | `MONGO_URI` belum dipasang di terminal itu, atau database kosong | Pasang `MONGO_URI`, jalankan ulang server. Kalau masih, `python seed.py`. |
| `address already in use` | Server lama masih jalan | Tekan `Ctrl+C` di terminal lama, atau pakai `--port 8001`. |
| Tampilan masih yang lama | Cache browser | `Ctrl+F5`. |
| `FileNotFoundError ... sentiment.joblib` | Model belum dilatih | `python train.py`. |
| `git pull` menolak karena perubahan lokal | Ada file yang kamu ubah dan belum di-commit | Commit dulu, atau `git restore NAMA_FILE` kalau perubahannya tidak diperlukan. |
| Muncul `CONFLICT` | Kamu dan temanmu mengubah file yang sama | Jangan hapus apa-apa. Minta bantuan sebelum melanjutkan. |

## 6. Aturan keamanan

- **Jangan commit** connection string, password MongoDB, atau file berisi keduanya.
- Jangan kirim connection string lewat grup yang berisi orang di luar kelompok, dan jangan pasang di screenshot.
- Setiap anggota commit dari akun GitHub masing-masing. Nilai kontribusi dilihat dari commit.

## 7. Opsional: tidak mengetik `MONGO_URI` setiap hari

Kalau capek mengetik ulang, simpan sekali di akun Windows milikmu (bukan di folder proyek, jadi tidak ikut ke GitHub):
```
setx MONGO_URI "mongodb+srv://USERNAME:PASSWORD@pdttwisatabali.xxxxx.mongodb.net/?retryWrites=true&w=majority"
```
Setelah itu **tutup VS Code sepenuhnya lalu buka lagi**. Terminal baru akan membaca variabel itu otomatis. Cek dengan `$env:MONGO_URI.Length`. Gunakan cara ini hanya di laptop pribadimu, bukan di komputer bersama atau komputer kampus.

## 8. Ringkasan satu layar

```
(mulai)   git pull
          $env:MONGO_URI="..."          <- kalau terminal baru
          python -m uvicorn app.main:app --reload
          buka http://localhost:8000

(selesai) Ctrl+C
          git pull
          git add .
          git commit -m "..."
          git push
```
