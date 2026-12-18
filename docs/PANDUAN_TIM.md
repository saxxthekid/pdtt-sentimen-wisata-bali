# Panduan Tim: Proyek PDTT Kasus 1 (Sentimen Wisata Bali)

Repositori: https://github.com/saxxthekid/pdtt-sentimen-wisata-bali

## 0. Sebelum mulai

1. Kirim username GitHub kamu ke pemilik repositori (saxxthekid).
2. Terima undangan collaborator lewat e-mail atau notifikasi di github.com.

## 1. Pasang aplikasi (sekali saja, Windows)

1. **Python** dari python.org. Centang **"Add python.exe to PATH"** di layar pertama installer.
2. **Git** dari git-scm.com. Klik Next terus dengan pilihan bawaan.
3. **VS Code** dari code.visualstudio.com.
4. Tutup lalu buka lagi VS Code. Pilih **Terminal → New Terminal**, lalu cek:

```
python --version
git --version
```

Keduanya harus menampilkan nomor versi.

## 2. Isi identitas Git

Pakai nama dan e-mail milikmu sendiri, sama dengan e-mail akun GitHub. Commit dihitung dari e-mail ini.

```
git config --global user.name "Nama Kamu"
git config --global user.email "emailkamu@gmail.com"
```

## 3. Ambil proyek

```
git clone https://github.com/saxxthekid/pdtt-sentimen-wisata-bali.git
```

1. Di VS Code pilih **File → Open Folder**, lalu pilih folder `pdtt-sentimen-wisata-bali`.
2. Pastikan folder yang dibuka langsung berisi `train.py`. Kalau ada folder di dalam folder, buka yang sebelah dalam.
3. Buka terminal baru, lalu jalankan:

```
python -m pip install -r requirements.txt
python train.py
```

**Berhasil kalau** muncul tulisan `Model terbaik disimpan`.

## 4. Kebiasaan kerja

Saat mulai bekerja:

```
git pull
```

Setelah selesai satu pekerjaan kecil:

```
git add .
git commit -m "tulis apa yang dikerjakan"
git pull
git push
```

- Commit kecil dan sering, dari akun masing-masing. Nilai kontribusi (faktor 0,5 sampai 1,0) dilihat dari riwayat commit.
- Kalau `git push` ditolak (`rejected`), jalankan `git pull` lalu `git push` lagi.
- Kalau muncul `CONFLICT`, jangan hapus apa-apa. Kabari grup.

## 5. Pembagian file (supaya tidak bentrok)

| Peran | File yang jadi tanggung jawab |
|---|---|
| A. Data dan preprocessing | `data/`, `make_sample_data.py`, fungsi `preprocess` di `app/ml.py` |
| B. Model | `train.py`, `notebooks/`, hasil di `docs/` |
| C. MongoDB dan API | `app/main.py`, `app/db.py`, `seed.py` |
| D. Web dan dokumen | `app/static/`, laporan, artikel, slide |

Mau mengubah file milik peran lain? Kabari orangnya dulu. Pembagian ini usulan, sesuaikan dengan kesepakatan kelompok.

## 6. Aturan keamanan

- **Jangan commit** connection string MongoDB atau password. Simpan lewat variabel lingkungan (lihat `README.md`).
- **Jangan simpan** nama reviewer atau data pribadi di data.
- Pengumpulan ulasan lewat Google Sheets bersama. Satu orang saja yang menyimpan CSV dan meng-commit-nya.

## 7. Tugas pertama

1. Semua anggota berhasil clone dan menjalankan `train.py`.
2. Tiap orang membuat satu commit dari akunnya (misalnya menambah nama di README), lalu push.
