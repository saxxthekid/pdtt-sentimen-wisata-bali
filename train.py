"""Melatih & membandingkan: (1) variasi preprocessing, (2) tiga model. Hasil -> docs/*.csv, models/sentiment.joblib"""
import time, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_recall_fscore_support
from app.ml import preprocess

df = pd.read_csv('data/ulasan_wisata_bali.csv').dropna(subset=['ulasan', 'sentimen'])
print(df['sentimen'].value_counts())
tr, te = train_test_split(df, test_size=.2, stratify=df['sentimen'], random_state=42)

def vec(steps):
    a = tr['ulasan'].apply(lambda t: preprocess(t, steps)); b = te['ulasan'].apply(lambda t: preprocess(t, steps))
    tf = TfidfVectorizer(ngram_range=(1, 2), min_df=2); return tf, tf.fit_transform(a), tf.transform(b), a

# 1) Evaluasi sebelum-sesudah preprocessing (model baseline sama: Logistic Regression)
LADDER = [('Teks mentah', ()), ('+ case folding & pembersihan', ('clean',)), ('+ normalisasi slang', ('clean', 'slang')),
          ('+ stopword removal', ('clean', 'slang', 'stop')), ('+ stemming', ('clean', 'slang', 'stop', 'stem'))]
rows = []
for nama, steps in LADDER:
    tf, Xtr, Xte, txt = vec(steps)
    m = LogisticRegression(max_iter=1000, class_weight='balanced').fit(Xtr, tr['sentimen'])
    f1 = precision_recall_fscore_support(te['sentimen'], m.predict(Xte), average='macro', zero_division=0)[2]
    rows.append(dict(tahap=nama, rata_kata=round(txt.str.split().str.len().mean(), 2), kosakata=len(tf.vocabulary_), f1_macro=round(f1, 4), steps=steps))
prep = pd.DataFrame(rows); print(prep.drop(columns='steps')); prep.drop(columns='steps').to_csv('docs/hasil_preprocessing.csv', index=False)
best_steps = prep.sort_values('f1_macro', ascending=False).iloc[0]['steps']; print('Preprocessing terbaik:', best_steps)

# 2) Perbandingan model
tf, Xtr, Xte, _ = vec(best_steps)
MODELS = {'NaiveBayes': MultinomialNB(), 'LinearSVC': LinearSVC(class_weight='balanced'),
          'LogisticRegression': LogisticRegression(max_iter=1000, class_weight='balanced')}
hasil, fitted, cms = [], {}, []
for nama, m in MODELS.items():
    t0 = time.time(); m.fit(Xtr, tr['sentimen']); tl = time.time() - t0
    t0 = time.time(); p = m.predict(Xte); tu = time.time() - t0
    pr, rc, f1, _ = precision_recall_fscore_support(te['sentimen'], p, average='macro', zero_division=0)
    hasil.append(dict(model=nama, akurasi=round(accuracy_score(te['sentimen'], p), 4), presisi=round(pr, 4), recall=round(rc, 4),
                      f1_macro=round(f1, 4), waktu_latih_s=round(tl, 4), waktu_prediksi_s=round(tu, 4)))
    fitted[nama] = m
    cms.append(f'== {nama} ==\n{classification_report(te["sentimen"], p, zero_division=0)}\n{m.classes_}\n{confusion_matrix(te["sentimen"], p, labels=m.classes_)}\n')
res = pd.DataFrame(hasil); print(res); res.to_csv('docs/hasil_model.csv', index=False)
open('docs/confusion_matrix.txt', 'w', encoding='utf-8').write('\n'.join(cms)); print('\n'.join(cms))
best = res.sort_values('f1_macro', ascending=False).iloc[0]['model']
joblib.dump({'model': fitted[best], 'tfidf': tf, 'steps': best_steps, 'nama': best}, 'models/sentiment.joblib')
print('Model terbaik disimpan:', best)
