"""Memeriksa CSV ulasan sebelum dipakai train.py / seed.py.
Pakai:  python check_data.py FILE.csv            (hanya laporan)
        python check_data.py FILE.csv --simpan   (rapikan lalu timpa data/ulasan_wisata_bali.csv)
"""
import sys, re, pandas as pd
OUT = 'data/ulasan_wisata_bali.csv'
KOLOM = ['id', 'objek', 'kabupaten', 'tanggal', 'rating', 'ulasan', 'sentimen']
LABEL = {'positif', 'negatif', 'netral'}
if len(sys.argv) < 2: sys.exit(__doc__)
df = pd.read_csv(sys.argv[1])
df.columns = [c.strip().lower() for c in df.columns]
hilang = [c for c in KOLOM[1:] if c not in df.columns]
if hilang: sys.exit(f'GAGAL: kolom tidak ada: {hilang}. Judul kolom harus: {KOLOM}')
n0 = len(df)
df = df.dropna(subset=['ulasan']).copy()
for c in ['objek', 'kabupaten', 'ulasan', 'sentimen']: df[c] = df[c].astype(str).str.strip()
df['sentimen'] = df['sentimen'].str.lower()
df['tanggal'] = pd.to_datetime(df['tanggal'], errors='coerce')
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
masalah, peringatan = [], []
def cek(mask, teks, daftar=masalah):
    if mask.any(): daftar.append(f'{teks}: baris {", ".join(str(i + 2) for i in df.index[mask][:15])}' + (' ...' if mask.sum() > 15 else ''))
cek(~df['sentimen'].isin(LABEL), 'Sentimen kosong/salah (harus positif, negatif, netral)')
cek(df['tanggal'].isna(), 'Tanggal tidak terbaca (format 2026-03-15)')
cek(~df['rating'].between(1, 5), 'Rating bukan angka 1-5')
cek(df['ulasan'].str.len() < 10, 'Ulasan kurang dari 10 karakter')
cek(df['objek'].isin(['', 'nan']) | df['kabupaten'].isin(['', 'nan']), 'Objek/kabupaten kosong')
cek(df['ulasan'].str.contains(r'(?:\+62|\b08\d{7,})|[\w.]+@[\w.]+\.\w+|https?://', regex=True), 'Ada nomor HP/e-mail/tautan di teks (hapus, data pribadi)')
cek(df['ulasan'].str.lower().duplicated(keep=False), 'Ulasan ganda', peringatan)
k = df.groupby('objek')['kabupaten'].nunique(); cek(df['objek'].isin(k[k > 1].index), 'Satu objek punya >1 kabupaten (ketik tidak konsisten)')
print(f'Baris terbaca: {len(df)} (baris kosong dibuang: {n0 - len(df)})')
print('\nPer sentimen:\n', df['sentimen'].value_counts().to_string())
print('\nPer objek:\n', df.groupby(['kabupaten', 'objek']).size().to_string())
if len(df) < 300: masalah.append(f'Jumlah ulasan {len(df)} < 300 (syarat dosen)')
if df['objek'].nunique() < 5: masalah.append(f'Objek wisata {df["objek"].nunique()} < 5 (syarat dosen)')
kecil = df['sentimen'].value_counts(normalize=True)
if len(kecil) and kecil.min() < .15: peringatan.append(f'Kelas "{kecil.idxmin()}" hanya {kecil.min():.0%}; tambah contoh kelas itu')
print('\nMASALAH (harus diperbaiki):' if masalah else '\nTidak ada masalah.'); [print(' -', m) for m in masalah]
if peringatan: print('PERINGATAN:'); [print(' -', m) for m in peringatan]
if '--simpan' in sys.argv:
    if masalah: sys.exit('\nTidak disimpan: perbaiki masalah di atas dulu.')
    df = df.drop_duplicates('ulasan').reset_index(drop=True); df['id'] = df.index + 1
    df['tanggal'] = df['tanggal'].dt.strftime('%Y-%m-%d'); df['rating'] = df['rating'].astype(int)
    df[KOLOM].to_csv(OUT, index=False, encoding='utf-8'); print(f'\nTersimpan: {OUT} ({len(df)} baris)')
