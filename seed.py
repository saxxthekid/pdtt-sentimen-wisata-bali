"""Memuat data awal ke MongoDB (koleksi reviews + predictions). Jalankan sekali: python seed.py"""
import pandas as pd
from datetime import datetime, timezone
from app import db, ml
df = pd.read_csv('data/ulasan_wisata_bali.csv')
db.reviews.delete_many({}); db.predictions.delete_many({})
for r in df.itertuples():
    tgl = datetime.strptime(str(r.tanggal)[:10], '%Y-%m-%d').replace(tzinfo=timezone.utc)  # simpan sebagai datetime
    rid = db.reviews.insert_one(dict(objek=r.objek, kabupaten=r.kabupaten, ulasan=r.ulasan, rating=int(r.rating), tanggal=tgl, sumber='seed')).inserted_id
    label, skor = ml.predict(r.ulasan)
    db.predictions.insert_one(dict(review_id=rid, objek=r.objek, kabupaten=r.kabupaten, tanggal=tgl, sentimen=label, skor=skor,
        aspek=ml.deteksi_aspek(r.ulasan) if label == 'negatif' else [], model=ml.load()['nama'], diprediksi_pada=datetime.now(timezone.utc)))
db.reviews.create_index('objek'); db.predictions.create_index('review_id'); db.predictions.create_index('tanggal')
print('Selesai:', db.reviews.count_documents({}), 'ulasan dimuat')
