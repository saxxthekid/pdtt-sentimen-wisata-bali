"""Preprocessing + prediksi. Fungsi preprocess dipakai SAMA PERSIS oleh train.py dan API."""
import re, math, joblib
from pathlib import Path
BUNDLE = Path(__file__).resolve().parent.parent / 'models' / 'sentiment.joblib'
SLANG = {'gak':'tidak','ga':'tidak','nggak':'tidak','tdk':'tidak','bgt':'banget','yg':'yang','krn':'karena','sm':'sama',
         'udh':'sudah','jg':'juga','dgn':'dengan','sy':'saya','trs':'terus','lg':'lagi','bareng':'bersama'}
# kata negasi (tidak, kurang, belum) TIDAK dibuang karena mengubah makna sentimen
STOP = set('yang di ke dari dan atau ini itu ada pada untuk dengan saya kami kita juga adalah dalam akan oleh agar sudah saja'.split())
ASPEK = {'kebersihan':['kotor','sampah','bau','jorok','toilet','wc','berserakan'],
         'harga':['mahal','harga','tiket','biaya','tarif','pungli'],
         'akses':['jalan','macet','rusak','jauh','sempit','petunjuk','tangga','akses'],
         'parkir':['parkir','parkiran','penuh']}
_stemmer = None; _bundle = None

def preprocess(t, steps=('clean','slang','stop','stem')):
    t = str(t)
    if 'clean' in steps:
        t = re.sub(r'http\S+|www\.\S+', ' ', t.lower()); t = re.sub(r'[^a-z\s]', ' ', t); t = re.sub(r'\s+', ' ', t).strip()
    if 'slang' in steps: t = ' '.join(SLANG.get(w, w) for w in t.split())
    if 'stop' in steps: t = ' '.join(w for w in t.split() if w not in STOP)
    if 'stem' in steps:
        global _stemmer
        if _stemmer is None:
            from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
            _stemmer = StemmerFactory().create_stemmer()
        t = _stemmer.stem(t)
    return t

def load():
    global _bundle
    if _bundle is None: _bundle = joblib.load(BUNDLE)
    return _bundle

def predict(text):
    b = load(); m = b['model']
    x = b['tfidf'].transform([preprocess(text, b['steps'])])
    if hasattr(m, 'predict_proba'):
        p = m.predict_proba(x)[0]; i = int(p.argmax()); return str(m.classes_[i]), round(float(p[i]), 3)
    d = m.decision_function(x)[0]; i = int(d.argmax())
    return str(m.classes_[i]), round(1 / (1 + math.exp(-float(d[i]))), 3)

def deteksi_aspek(text):
    kata = set(preprocess(text, ('clean',)).split())
    return [a for a, kw in ASPEK.items() if kata & set(kw)] or ['lainnya']
