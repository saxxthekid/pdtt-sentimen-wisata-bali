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
best = res.sort_values('f1_macro', ascending=False).iloc[0]['model']; best_f1 = res['f1_macro'].max()
final = dict(model=fitted[best], tfidf=tf, steps=best_steps, nama=best)

# 3) Hyperparameter tuning (GridSearchCV, validasi silang 5-fold di data latih saja)
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
txt_tr = tr['ulasan'].apply(lambda t: preprocess(t, best_steps)); txt_te = te['ulasan'].apply(lambda t: preprocess(t, best_steps))
pipe = Pipeline([('tfidf', TfidfVectorizer(min_df=2)), ('clf', LogisticRegression(max_iter=1000, class_weight='balanced'))])
gs = GridSearchCV(pipe, {'tfidf__ngram_range': [(1, 1), (1, 2)], 'clf__C': [0.1, 1, 10, 100]}, scoring='f1_macro', cv=5).fit(txt_tr, tr['sentimen'])
p_t = gs.predict(txt_te); f1_t = precision_recall_fscore_support(te['sentimen'], p_t, average='macro', zero_division=0)[2]
print('Tuning:', gs.best_params_, 'F1 macro uji =', round(f1_t, 4), '(sebelum tuning:', best_f1, ')')
pd.DataFrame([dict(parameter_terbaik=str(gs.best_params_), f1_cv=round(gs.best_score_, 4), f1_uji_setelah=round(f1_t, 4), f1_uji_sebelum=best_f1, model_dasar='LogisticRegression')]).to_csv('docs/hasil_tuning.csv', index=False)
if f1_t > best_f1:
    final = dict(model=gs.best_estimator_.named_steps['clf'], tfidf=gs.best_estimator_.named_steps['tfidf'], steps=best_steps, nama='LogisticRegression (tuned)')

# 4) Analisis kesalahan: ulasan uji yang salah diprediksi
pred = final['model'].predict(final['tfidf'].transform(txt_te))
err = te.assign(prediksi=pred); err = err[err['sentimen'] != err['prediksi']][['objek', 'rating', 'ulasan', 'sentimen', 'prediksi']]
err.to_csv('docs/analisis_kesalahan.csv', index=False, encoding='utf-8'); print('Salah prediksi:', len(err), 'dari', len(te), '-> docs/analisis_kesalahan.csv')
joblib.dump(final, 'models/sentiment.joblib'); print('Model final disimpan:', final['nama'])
