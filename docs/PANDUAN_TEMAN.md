# Panduan: Menjalankan Proyek di PC Teman Kelompok

Repositori: https://github.com/saxxthekid/pdtt-sentimen-wisata-bali
Perintah di bawah untuk Windows (PowerShell). Untuk Mac/Linux lihat catatan di bagian akhir.

Ada dua cara memakai MongoDB. Pilih satu bersama kelompok.

| Cara | Cocok untuk | Catatan |
|---|---|---|
| **A. Memakai cluster Atlas yang sama** | Semua anggota melihat data dan dashboard yang sama | Pemilik cluster membuat user untuk tiap teman. **Teman tidak boleh menjalankan `seed.py`.** |
| **B. Teman membuat cluster Atlas sendiri** | Teman ingin bereksperimen tanpa risiko mengubah data bersama | Teman menjalankan `train.py` dan `seed.py` di cluster miliknya sendiri |

## Cara A. Memakai cluster yang sama

### A1. Dikerjakan pemilik cluster (saxxthekid)

**Buat user database untuk tiap teman.** Jangan membagikan password milikmu sendiri.
1. Buka Atlas, lalu menu **Database Access** → **Add New Database User**.
2. Metode: **Password**. Isi username (misalnya `teman1`) dan password **huruf dan angka saja**.
3. Hak akses: **Read and write to any database**. Klik **Add User**.

**Izinkan IP teman.** Atlas memblokir semua IP yang belum terdaftar.
1. Minta teman membuka browser dan mencari "what is my ip", lalu mengirimkan alamat IP-nya.
2. Atlas → **Network Access** → **Add IP Address** → isi IP teman → **Confirm**. Tunggu status **Active**.
3. Alternatif untuk masa tugas saja: `0.0.0.0/0` (mengizinkan semua IP). Lebih praktis, tapi kurang aman. Hapus setelah tugas selesai. IP teman berubah kalau ia pindah jaringan.

**Kirim ke teman lewat chat pribadi** (bukan grup, bukan GitHub):
```
mongodb+srv://USERNAMETEMAN:PASSWORDTEMAN@pdttwisatabali.xxxxx.mongodb.net/?retryWrites=true&w=majority
```
Ganti `USERNAMETEMAN` dan `PASSWORDTEMAN` dengan user yang baru dibuat. Bagian `@pdttwisatabali...` ambil dari connection string milikmu.

### A2. Dikerjakan teman

**1. Pasang aplikasi (sekali saja)**
- Python dari python.org. Di layar pertama installer, **centang "Add python.exe to PATH"**.
- Git dari git-scm.com (klik Next terus).
- VS Code dari code.visualstudio.com.
- Tutup lalu buka lagi VS Code. Cek di **Terminal → New Terminal**:
```
python --version
git --version
```

**2. Isi identitas Git** dengan nama dan e-mail milikmu sendiri, sama dengan akun GitHub:
```
git config --global user.name "Nama Kamu"
git config --global user.email "emailkamu@gmail.com"
```

**3. Terima undangan GitHub** dari pemilik repositori (lewat e-mail atau notifikasi di github.com).

**4. Ambil proyek**
```
git clone https://github.com/saxxthekid/pdtt-sentimen-wisata-bali.git
```
Di VS Code pilih **File → Open Folder**, lalu pilih folder `pdtt-sentimen-wisata-bali` yang **langsung berisi** `train.py`. Buka terminal baru, lalu cek dengan `dir`.

**5. Pasang library**
```
python -m pip install -r requirements.txt
```

**6. Pasang `MONGO_URI`** dengan connection string dari pemilik (satu baris utuh, dengan tanda kutip):
```
$env:MONGO_URI="mongodb+srv://USERNAMETEMAN:PASSWORDTEMAN@pdttwisatabali.xxxxx.mongodb.net/?retryWrites=true&w=majority"
```
Uji koneksi:
```
python -c "from app import db; print(db.reviews.count_documents({}), db.predictions.count_documents({}))"
```
Berhasil kalau muncul dua angka (misalnya `399 399`).

**7. Jalankan server**
```
python -m uvicorn app.main:app --reload
```
Buka di browser biasa: http://localhost:8000 dan http://localhost:8000/dashboard.html. Tekan `Ctrl+F5`.

**Penting untuk teman di Cara A:**
- **Jangan menjalankan `python seed.py`.** Perintah itu menghapus seluruh isi koleksi bersama lalu memasukkan ulang dari CSV.
- Data di dashboard adalah data yang sama dengan milik pemilik. Ulasan yang kamu masukkan lewat form ikut tersimpan di cluster bersama dan terlihat oleh semua.
- Kalau muncul `FileNotFoundError ... sentiment.joblib`, jalankan `python train.py` (aman, hanya membuat file model di laptopmu).

## Cara B. Cluster Atlas sendiri

1. Daftar di mongodb.com/atlas, lalu buat cluster **Free** (bukan M10, jangan centang Preload sample dataset). Region Singapore.
2. Buat user database dan klik **Add My Current IP Address**.
3. Ambil connection string dari **Connect → Drivers → Python**, ganti `<db_password>` dengan passwordmu.
4. Lakukan langkah A2 nomor 1 sampai 6 dengan connection string milikmu sendiri.
5. Latih model dan isi database milikmu:
```
python train.py
python seed.py
```
6. Jalankan server seperti A2 nomor 7.

## Setiap hari setelah itu

```
git pull
$env:MONGO_URI="..."          <- tiap membuka terminal baru
python -m uvicorn app.main:app --reload
```
Setelah mengerjakan sesuatu:
```
git pull
git add .
git commit -m "tulis apa yang dikerjakan"
git push
```
Commit selalu dari akun GitHub masing-masing, karena nilai kontribusi dilihat dari commit.

## Kalau ada masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `ServerSelectionTimeoutError` | IP belum diizinkan atau berubah | Minta pemilik menambahkan IP di Network Access (Cara A), atau tambahkan sendiri (Cara B) |
| `Authentication failed` | Username atau password salah | Salin ulang dari pemilik, atau buat password baru di Atlas |
| `Could not open requirements file` | Terminal tidak di folder proyek | `dir`, lalu buka folder yang benar lewat File → Open Folder |
| `git` atau `python` tidak dikenali | VS Code belum di-restart | Tutup VS Code sepenuhnya, buka lagi |
| Dashboard menulis "Data belum bisa dimuat" | `MONGO_URI` belum dipasang di terminal itu | Pasang lagi, lalu jalankan ulang server |
| `address already in use` | Server lama masih jalan | `Ctrl+C` di terminal lama, atau pakai `--port 8001` |

## Aturan keamanan

- Jangan commit connection string atau password ke GitHub.
- Kirim connection string hanya lewat chat pribadi. Jangan pasang di screenshot.
- Pemilik cluster menghapus user dan IP teman di Atlas setelah tugas selesai.

## Catatan Mac/Linux

- Ganti `python` dengan `python3` kalau tidak dikenali.
- Pasang `MONGO_URI` dengan `export MONGO_URI="..."` (bukan `$env:`).
- Cek dengan `echo $MONGO_URI`.
