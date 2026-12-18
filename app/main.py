import os, time, logging
from collections import Counter
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pymongo.errors import PyMongoError
from . import db, ml

logging.basicConfig(filename='api.log', level=logging.INFO)
app = FastAPI(title='API Sentimen Wisata Bali')

class UlasanIn(BaseModel):
    objek: str = Field(min_length=2, max_length=80)
    kabupaten: str = Field(min_length=3, max_length=40)
    ulasan: str = Field(min_length=10, max_length=2000)

@app.middleware('http')  # middleware: log setiap request + tangkap error tak terduga
async def log_request(request: Request, call_next):
    t0 = time.time()
    try:
        resp = await call_next(request)
    except Exception:
        logging.exception('error tak terduga')
        return JSONResponse({'detail': 'Terjadi kesalahan server'}, status_code=500)
    logging.info('%s %s %s %.0fms', request.method, request.url.path, resp.status_code, (time.time() - t0) * 1000)
    return resp

def db_call(fn):
    try: return fn()
    except PyMongoError: raise HTTPException(503, 'Database tidak tersedia. Periksa MONGO_URI.')

@app.get('/health')
def health(): return {'status': 'ok'}

@app.post('/api/predict')  # 1. input -> prediksi -> simpan ke 2 koleksi
def predict(d: UlasanIn, x_api_key: str = Header(default='')):
    if x_api_key != os.getenv('API_KEY', 'dev-key'): raise HTTPException(401, 'API key tidak valid')
    label, skor = ml.predict(d.ulasan)
    aspek = ml.deteksi_aspek(d.ulasan) if label == 'negatif' else []
    now = datetime.now(timezone.utc)
    def simpan():
        rid = db.reviews.insert_one({**d.model_dump(), 'tanggal': now, 'sumber': 'form'}).inserted_id
        db.predictions.insert_one(dict(review_id=rid, objek=d.objek, kabupaten=d.kabupaten, tanggal=now, sentimen=label,
                                       skor=skor, aspek=aspek, model=ml.load()['nama'], diprediksi_pada=now))
    db_call(simpan)
    return {'sentimen': label, 'skor': skor, 'aspek': aspek}

@app.get('/api/reviews')  # 2. daftar data
def list_reviews(objek: str | None = None, limit: int = 50):
    q = {'objek': objek} if objek else {}
    docs = db_call(lambda: list(db.reviews.find(q).sort('tanggal', -1).limit(min(limit, 200))))
    return [{**x, '_id': str(x['_id'])} for x in docs]

def pipeline(p): return db_call(lambda: list(db.predictions.aggregate(p)))

@app.get('/api/stats')  # 3. statistik dashboard (pipeline agregasi MongoDB)
def stats():
    per_objek = pipeline([{'$group': {'_id': {'kabupaten': '$kabupaten', 'objek': '$objek', 'sentimen': '$sentimen'}, 'n': {'$sum': 1}}},
                          {'$sort': {'_id.kabupaten': 1, '_id.objek': 1}}])
    tren = pipeline([{'$group': {'_id': {'bulan': {'$dateToString': {'format': '%Y-%m', 'date': '$tanggal'}}, 'sentimen': '$sentimen'}, 'n': {'$sum': 1}}},
                     {'$sort': {'_id.bulan': 1}}])
    aspek = pipeline([{'$match': {'sentimen': 'negatif'}}, {'$unwind': '$aspek'},
                      {'$group': {'_id': {'objek': '$objek', 'aspek': '$aspek'}, 'n': {'$sum': 1}}}])
    ids = [p['review_id'] for p in db_call(lambda: list(db.predictions.find({'sentimen': 'negatif'}, {'review_id': 1}).limit(3000)))]
    teks = db_call(lambda: list(db.reviews.find({'_id': {'$in': ids}}, {'ulasan': 1})))
    kata = Counter(w for t in teks for w in ml.preprocess(t['ulasan'], ('clean', 'slang', 'stop')).split() if len(w) > 3 and w != 'tidak')
    return {'per_objek': [{**x['_id'], 'n': x['n']} for x in per_objek], 'tren': [{**x['_id'], 'n': x['n']} for x in tren],
            'aspek': [{**x['_id'], 'n': x['n']} for x in aspek], 'kata': kata.most_common(30)}

SARAN = {'kebersihan': 'tambah petugas kebersihan dan tempat sampah', 'harga': 'tinjau tarif tiket dan tindak pungli',
         'akses': 'perbaiki jalan dan papan petunjuk', 'parkir': 'tata ulang pengelolaan parkir', 'lainnya': 'telaah keluhan umum'}

@app.get('/api/recommendations')  # 4. objek yang perlu dievaluasi (3 bulan terakhir)
def recommendations(hari: int = 90):
    since = datetime.now(timezone.utc) - timedelta(days=max(7, min(hari, 730)))
    rows = pipeline([{'$match': {'tanggal': {'$gte': since}}},
                     {'$group': {'_id': {'objek': '$objek', 'kabupaten': '$kabupaten', 'sentimen': '$sentimen'}, 'n': {'$sum': 1}}}])
    asp = pipeline([{'$match': {'tanggal': {'$gte': since}, 'sentimen': 'negatif'}}, {'$unwind': '$aspek'},
                    {'$group': {'_id': {'objek': '$objek', 'aspek': '$aspek'}, 'n': {'$sum': 1}}}])
    agg, dom = {}, {}
    for r in rows:
        k = (r['_id']['objek'], r['_id']['kabupaten']); a = agg.setdefault(k, {'n': 0, 'neg': 0}); a['n'] += r['n']
        if r['_id']['sentimen'] == 'negatif': a['neg'] += r['n']
    for r in asp: dom.setdefault(r['_id']['objek'], Counter())[r['_id']['aspek']] += r['n']
    out = []
    for (objek, kab), a in agg.items():
        p = round(100 * a['neg'] / a['n'], 1)
        prio = 'Tinggi' if p > 35 and a['n'] > 30 else ('Sedang' if p >= 20 else 'Rendah')
        top = [x for x, _ in dom.get(objek, Counter()).most_common(2)]
        out.append(dict(objek=objek, kabupaten=kab, n=a['n'], persen_negatif=p, prioritas=prio, aspek_dominan=top,
                        saran=('Evaluasi: ' + '; '.join(SARAN[x] for x in top)) if top and prio != 'Rendah' else 'Pertahankan kualitas layanan'))
    return sorted(out, key=lambda x: -x['persen_negatif'])


def agg_r(p): return db_call(lambda: list(db.reviews.aggregate(p)))
JOIN = [{'$lookup': {'from': 'reviews', 'localField': 'review_id', 'foreignField': '_id', 'as': 'r'}}, {'$unwind': '$r'}]

def kata_teratas(sent, n=18):
    ids = [x['review_id'] for x in db_call(lambda: list(db.predictions.find({'sentimen': sent}, {'review_id': 1}).limit(3000)))]
    teks = db_call(lambda: list(db.reviews.find({'_id': {'$in': ids}}, {'ulasan': 1})))
    c = Counter(w for t in teks for w in ml.preprocess(t['ulasan'], ('clean', 'slang', 'stop')).split() if len(w) > 3 and w != 'tidak')
    return c.most_common(n)

@app.get('/api/insights')  # 5. statistik detail: rating, panjang ulasan, kata per sentimen, ulasan terbaru
def insights():
    r2 = lambda v: round(v, 2) if v is not None else None
    per_objek = agg_r([{'$group': {'_id': {'objek': '$objek', 'kabupaten': '$kabupaten'}, 'n': {'$sum': 1}, 'rating': {'$avg': '$rating'},
                                   'kata': {'$avg': {'$size': {'$split': ['$ulasan', ' ']}}}}}, {'$sort': {'_id.kabupaten': 1, '_id.objek': 1}}])
    dist = agg_r([{'$group': {'_id': '$rating', 'n': {'$sum': 1}}}, {'$sort': {'_id': 1}}])
    per_sent = pipeline(JOIN + [{'$group': {'_id': '$sentimen', 'n': {'$sum': 1}, 'rating': {'$avg': '$r.rating'}, 'skor': {'$avg': '$skor'},
                                            'kata': {'$avg': {'$size': {'$split': ['$r.ulasan', ' ']}}}}}])
    terbaru = pipeline([{'$sort': {'tanggal': -1}}, {'$limit': 30}] + JOIN + [{'$project': {'_id': 0, 'objek': 1, 'sentimen': 1, 'skor': 1, 'aspek': 1,
                        'tanggal': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$tanggal'}}, 'ulasan': '$r.ulasan', 'rating': '$r.rating'}}])
    return {'per_objek': [{**x['_id'], 'n': x['n'], 'rating': r2(x['rating']), 'kata': r2(x['kata'])} for x in per_objek],
            'rating': [{'rating': x['_id'], 'n': x['n']} for x in dist],
            'per_sentimen': [{'sentimen': x['_id'], 'n': x['n'], 'rating': r2(x['rating']), 'kata': r2(x['kata']), 'skor': r2(x['skor'])} for x in per_sent],
            'kata_positif': kata_teratas('positif'), 'kata_negatif': kata_teratas('negatif'), 'terbaru': terbaru}

app.mount('/', StaticFiles(directory='app/static', html=True), name='static')
