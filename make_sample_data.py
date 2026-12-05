"""Membuat data CONTOH (sintetis) agar sistem bisa dicoba. GANTI dengan ulasan asli Anda."""
import random, csv
from datetime import date, timedelta
random.seed(7)
OBJEK = {'Tanah Lot':('Tabanan',.35),'Pantai Kuta':('Badung',.5),'Ubud Monkey Forest':('Gianyar',.2),
         'Pura Besakih':('Karangasem',.15),'Danau Beratan':('Tabanan',.25),'Pantai Sanur':('Denpasar',.3)}
POS = ['pemandangannya bagus bgt','tempatnya indah dan bersih','pelayanan petugas ramah','suasananya nyaman dan sejuk',
       'sangat puas berkunjung kesini','recommended banget buat keluarga','sunset nya keren','fotonya cantik cantik','pengelolaannya rapi']
NEG = ['parkirnya mahal dan penuh','toilet kotor dan bau','harga tiket mahal tidak sebanding','jalan menuju lokasi rusak dan macet',
       'banyak sampah berserakan','ada pungli dari juru parkir','kecewa tempatnya kotor','akses sempit dan jauh','gak nyaman terlalu ramai']
NET = ['buka dari jam 8 pagi sampai sore','tiket masuk dibayar di loket','lokasinya di dekat jalan utama',
       'datang bareng keluarga hari minggu','ada area parkir dan toilet','kami datang sekitar jam 4 sore']
GLUE = [' ',' dan ',' tapi ',', ']
def ulasan(s):
    if s=='positif': f=random.sample(POS,random.choice([1,2,2]))
    elif s=='negatif': f=random.sample(NEG,random.choice([1,2]))+([random.choice(POS)] if random.random()<.35 else [])
    else: f=random.sample(NET,2)
    random.shuffle(f); t=f[0]
    for x in f[1:]: t+=random.choice(GLUE)+x
    return t
rows=[]
for i in range(1,421):
    o=random.choice(list(OBJEK)); kab,pn=OBJEK[o]
    r=random.random(); s='negatif' if r<pn else ('netral' if r<pn+.15 else 'positif')
    rating={'positif':random.choice([4,5,5]),'negatif':random.choice([1,2,2,3]),'netral':3}[s]
    d=date(2026,1,1)+timedelta(days=random.randint(0,340))
    rows.append([i,o,kab,d.isoformat(),rating,ulasan(s),s])
with open('data/ulasan_wisata_bali.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['id','objek','kabupaten','tanggal','rating','ulasan','sentimen']); w.writerows(rows)
print('OK', len(rows), 'baris -> data/ulasan_wisata_bali.csv')
