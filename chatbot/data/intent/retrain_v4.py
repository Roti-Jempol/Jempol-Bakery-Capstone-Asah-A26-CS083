import re, json, gzip, math, difflib, sys
import numpy as np, pandas as pd, sklearn
from sklearn.pipeline import Pipeline, make_union
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import f1_score, accuracy_score, classification_report, confusion_matrix
sys.path.insert(0, ".")
import aug_data as A

# ====== preprocess & SLANG: SALINAN PERSIS dari notebook (JANGAN diubah) ======
SLANG = {
    "yg": "yang", "gk": "tidak", "gak": "tidak", "ga": "tidak", "nggak": "tidak",
    "brp": "berapa", "brapa": "berapa", "hrg": "harga", "pesen": "pesan",
    "rb": "ribu", "rekom": "rekomendasi", "rekomen": "rekomendasi",
    "min": "admin", "jg": "juga", "tdk": "tidak", "bgt": "banget",
    "dgn": "dengan", "utk": "untuk", "krn": "karena", "sy": "saya", "aq": "aku"
}
def preprocess(t):
    t = str(t).lower()
    t = re.sub(r"(\d+)\s*(rb|k)\b", r"\1 ribu", t)
    t = re.sub(r"rp\.?\s?(\d[\d.]*)", lambda m: m.group(1).replace(".", "") + " rupiah", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)
    return " ".join(SLANG.get(w, w) for w in t.split())
assert len(SLANG) == 21

def md(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows(): out.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return "\n".join(out)

# ====== data ======
old = pd.read_csv("dataset_intent_jempol_bakery-v3.csv")
test = pd.read_csv("test_intent_jempol_bakery.csv")
aug = pd.DataFrame(A.TRAIN_AUG, columns=["text", "intent"]); aug["sumber_data"] = "sintetis_manual_dibantu_ai_v4"
reg = pd.DataFrame(A.REGRESI_TABEL + A.REGRESI_BARU, columns=["text", "intent"])
reg["sumber"] = ["tabel_masalah"] * len(A.REGRESI_TABEL) + ["baru"] * len(A.REGRESI_BARU)

full = pd.concat([old, aug], ignore_index=True)
full["clean"] = full.text.map(preprocess)
conf = full.groupby("clean").intent.nunique(); assert (conf > 1).sum() == 0, "konflik label"
n_dup = full.duplicated("clean").sum()
full = full.drop_duplicates("clean").drop(columns="clean").reset_index(drop=True)
print("duplikat dibuang:", n_dup, "| total latih:", len(full))

# ====== cek kebocoran ======
tr_clean = set(full.text.map(preprocess))
for name, d in (("test lama", test), ("regresi", reg)):
    leak = [t for t in d.text if preprocess(t) in tr_clean]
    print(f"bocor persis {name}:", len(leak), leak[:3]); assert not leak
def near(d, thr=0.88):
    out = []
    for t in d.text:
        c = preprocess(t)
        best = max(tr_clean, key=lambda x: difflib.SequenceMatcher(None, c, x).ratio())
        r = difflib.SequenceMatcher(None, c, best).ratio()
        if r >= thr: out.append((t, best, round(r, 2)))
    return out
for name, d in (("test lama", test), ("regresi", reg)):
    nr = near(d); print(f"mirip >=0.88 ({name}):", len(nr))
    for x in nr: print("   ", x)

Xtr, ytr = full.text.map(preprocess), full.intent
Xte, yte = test.text.map(preprocess), test.intent
Xrg, yrg = reg.text.map(preprocess), reg.intent
Xold, yold = old.text.map(preprocess), old.intent

def make(C=5.0, cw="balanced"):
    return Pipeline([("f", make_union(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True))),
        ("c", LogisticRegression(max_iter=2000, class_weight=cw, C=C))])
skf = StratifiedKFold(5, shuffle=True, random_state=42)

def evalm(m, X, y):
    P = m.predict_proba(X); pr = m.classes_[P.argmax(1)]; return pr, P.max(1)

# ====== tuning (dipilih dari CV, BUKAN dari test) ======
rows = []
for cw in ("balanced", None):
    for C in (2.0, 5.0, 10.0, 20.0):
        m = make(C, cw); cvp = cross_val_predict(m, Xtr, ytr, cv=skf)
        rows.append({"class_weight": str(cw), "C": C, "CV macro-F1": round(f1_score(ytr, cvp, average="macro"), 4),
                     "CV akurasi": round(accuracy_score(ytr, cvp), 4)})
tune = pd.DataFrame(rows); print(tune.to_string(index=False))
best_row = tune.sort_values(["CV macro-F1", "C"], ascending=[False, True]).iloc[0]
cwb = None if best_row.class_weight == "None" else "balanced"; Cb = float(best_row.C)
# tie-break ke konfigurasi lama (balanced, C=5) bila selisih CV < 0.002
base_cv = tune[(tune.class_weight == "balanced") & (tune.C == 5.0)]["CV macro-F1"].iloc[0]
if best_row["CV macro-F1"] - base_cv < 0.002: cwb, Cb = "balanced", 5.0
print("Konfigurasi terpilih:", cwb, Cb)
sweep = []
for _cw in ("balanced", None):
    for _C in (2.0, 5.0, 10.0, 20.0):
        _m = make(_C, _cw).fit(Xtr, ytr); _p = _m.predict(Xte); _rp, _rc = evalm(_m, Xrg, yrg)
        sweep.append((str(_cw), _C, round(f1_score(yte, _p, average="macro"), 4), int(sum((a == b and c >= .5) for a, b, c in zip(_rp[:7], yrg[:7], _rc[:7]))), int(sum((a == b and c >= .5) for a, b, c in zip(_rp[7:], yrg[7:], _rc[7:])))))
print("SWEEP (informasi, bukan dasar pemilihan): cw, C, testF1, tabel/7, baru/33"); [print("  ", x) for x in sweep]

best = make(Cb, cwb).fit(Xtr, ytr)
cvp = cross_val_predict(make(Cb, cwb), Xtr, ytr, cv=skf)
cv_f1 = f1_score(ytr, cvp, average="macro")
pte = best.predict(Xte); te_acc = accuracy_score(yte, pte); te_f1 = f1_score(yte, pte, average="macro")

# model lama (v3, konfigurasi lama) untuk pembanding "sebelum"
oldm = make(5.0, "balanced").fit(Xold, yold)
cvp_old = cross_val_predict(make(5.0, "balanced"), Xold, yold, cv=skf)
reg_old_pred, reg_old_conf = evalm(oldm, Xrg, yrg)
reg_new_pred, reg_new_conf = evalm(best, Xrg, yrg)

print(f"\nCV macro-F1 baru {cv_f1:.4f} | lama {f1_score(yold, cvp_old, average='macro'):.4f}")
print(f"Test akurasi baru {te_acc:.4f} | macro-F1 baru {te_f1:.4f} | lama {f1_score(yte, oldm.predict(Xte), average='macro'):.4f}")
print(classification_report(yte, pte, zero_division=0))
cm = pd.DataFrame(confusion_matrix(yte, pte, labels=best.classes_), index=best.classes_, columns=best.classes_); print(cm)

regdf = reg.copy()
regdf["pred_lama"] = reg_old_pred; regdf["conf_lama"] = reg_old_conf.round(2)
regdf["pred_baru"] = reg_new_pred; regdf["conf_baru"] = reg_new_conf.round(2)
regdf["benar_baru(>=0.5)"] = [(p == y and c >= 0.5) for p, y, c in zip(reg_new_pred, regdf.intent, reg_new_conf)]
tab = regdf[regdf.sumber == "tabel_masalah"]
print("\nTabel masalah (7):"); print(tab[["text", "intent", "pred_lama", "conf_lama", "pred_baru", "conf_baru", "benar_baru(>=0.5)"]].to_string(index=False))
n_tab_ok = int(tab["benar_baru(>=0.5)"].sum())
bar = regdf[regdf.sumber == "baru"]; n_bar_ok = int(bar["benar_baru(>=0.5)"].sum())
print(f"Tabel masalah benar & conf>=0.5: {n_tab_ok}/7 | kalimat baru: {n_bar_ok}/{len(bar)}")
print("Salah/ragu di kalimat baru:"); print(bar[~bar["benar_baru(>=0.5)"]][["text", "intent", "pred_baru", "conf_baru"]].to_string(index=False))

# OOS lama
oos_pred, oos_conf = evalm(best, pd.Series([preprocess(t) for t in A.OOS_LAMA]), None)
oos_old_pred, oos_old_conf = evalm(oldm, pd.Series([preprocess(t) for t in A.OOS_LAMA]), None)
oosdf = pd.DataFrame({"Pertanyaan": A.OOS_LAMA, "Prediksi lama": oos_old_pred, "Conf lama": oos_old_conf.round(2),
                      "Prediksi baru": oos_pred, "Conf baru": oos_conf.round(2)})
oos_leak_tp = int(((oos_pred == "tanya_produk") & (oos_conf >= 0.5)).sum())
print(oosdf.to_string(index=False)); print("OOS lolos sbg tanya_produk conf>=0.5:", oos_leak_tp)

reg2 = pd.DataFrame(A.REGRESI2, columns=["text", "intent"])
leak2 = [t for t in reg2.text if preprocess(t) in tr_clean]; print("bocor persis regresi2:", len(leak2)); assert not leak2
r2p, r2c = evalm(best, reg2.text.map(preprocess), None)
reg2["pred"] = r2p; reg2["conf"] = r2c.round(2); reg2["benar(>=0.5)"] = [(p == y and c >= .5) for p, y, c in zip(r2p, reg2.intent, r2c)]
r2_acc = float((r2p == reg2.intent).mean()); r2_ok = int(reg2["benar(>=0.5)"].sum())
print(f"REGRESI-2 (belum pernah dipakai): intent benar {r2_acc:.2f} | benar & conf>=0.5: {r2_ok}/{len(reg2)}")
print(reg2[~reg2["benar(>=0.5)"]].to_string(index=False))
nr2 = near(reg2, 0.8); print("mirip >=0.80 regresi2:", len(nr2)); [print("   ", x) for x in nr2]
reg2.to_csv("regresi2_intent_jempol_bakery.csv", index=False)
# ====== export lite (format persis seperti notebook cell 16) ======
union = best.named_steps["f"]; clf = best.named_steps["c"]
wv = union.transformer_list[0][1]; cv_ = union.transformer_list[1][1]
n_word = len(wv.vocabulary_); n_cls = len(clf.classes_)
assert list(clf.classes_) == ["di_luar_topik", "info_toko", "keluhan", "pemesanan", "rekomendasi", "tanya_produk"]
payload = {
    "classes": clf.classes_.tolist(),
    "intercept": [round(float(x), 6) for x in clf.intercept_],
    "word_ngram_range": list(wv.ngram_range), "char_ngram_range": list(cv_.ngram_range),
    "word_table": {t: [round(float(wv.idf_[i]), 6)] + [round(float(clf.coef_[c, i]), 6) for c in range(n_cls)] for t, i in wv.vocabulary_.items()},
    "char_table": {t: [round(float(cv_.idf_[i]), 6)] + [round(float(clf.coef_[c, n_word + i]), 6) for c in range(n_cls)] for t, i in cv_.vocabulary_.items()},
}
with gzip.open("intent_model_lite.json.gz", "wt", encoding="utf-8", compresslevel=9) as f:
    json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
import os; size_kb = os.path.getsize("intent_model_lite.json.gz") / 1024
print(f"lite: {size_kb:.1f} KB | word {len(payload['word_table'])} | char {len(payload['char_table'])}")

# ====== paritas: pure Python vs sklearn (mengikuti spesifikasi TASK) ======
TOKEN_RE = re.compile(r"(?u)\b\w\w+\b")
with gzip.open("intent_model_lite.json.gz", "rt", encoding="utf-8") as f: D = json.load(f)
def lite_predict(raw):
    cleaned = preprocess(raw); classes = D["classes"]; nc = len(classes); logits = list(D["intercept"])
    toks = TOKEN_RE.findall(cleaned); w = {}
    for n in range(D["word_ngram_range"][0], D["word_ngram_range"][1] + 1):
        for i in range(len(toks) - n + 1):
            g = " ".join(toks[i:i + n]); w[g] = w.get(g, 0) + 1
    c = {}
    for word in cleaned.split():
        padded = f" {word} "
        for n in range(D["char_ngram_range"][0], min(D["char_ngram_range"][1], len(padded)) + 1):
            for i in range(len(padded) - n + 1):
                g = padded[i:i + n]; c[g] = c.get(g, 0) + 1
    for counts, table in ((w, D["word_table"]), (c, D["char_table"])):
        vals, sq = [], 0.0
        for g, cnt in counts.items():
            row = table.get(g)
            if row is not None:
                v = (1.0 + math.log(cnt)) * row[0]; vals.append((v, row)); sq += v * v
        if sq > 0:
            inv = 1.0 / math.sqrt(sq)
            for v, row in vals:
                for k in range(nc): logits[k] += v * inv * row[k + 1]
    m = max(logits); ex = [math.exp(x - m) for x in logits]; s = sum(ex); p = [e / s for e in ex]
    return classes[max(range(nc), key=lambda i: p[i])], p
par = list(test.text) + list(reg.text) + A.OOS_LAMA
par = list(dict.fromkeys(par)); mx, mis = 0.0, 0
for t in par:
    sp = best.predict_proba([preprocess(t)])[0]; spc = best.classes_[int(sp.argmax())]
    lp, pp = lite_predict(t); mx = max(mx, max(abs(float(a) - b) for a, b in zip(sp, pp))); mis += int(spc != lp)
print(f"PARITAS: {len(par)} kalimat | mismatch {mis} | max selisih prob {mx:.2e}")
assert mis == 0 and mx < 1e-4

# ====== kriteria lulus ======
crit = {
 "Test macro-F1 (60 baris lama) >= 0.949": te_f1 >= 0.949 - 1e-9,
 "Tabel masalah >= 6/7 benar & conf >= 0.5": n_tab_ok >= 6,
 "OOS lama: tidak ada tanya_produk conf >= 0.5": oos_leak_tp == 0,
 "Paritas: mismatch 0 & selisih < 1e-4": mis == 0 and mx < 1e-4,
}
for k, v in crit.items(): print(("LULUS " if v else "GAGAL ") + k)

# ====== deliverables ======
full.to_csv("dataset_intent_jempol_bakery-v4.csv", index=False)
reg.to_csv("regresi_intent_jempol_bakery.csv", index=False)
json.dump({"best_model": "B: TF-IDF kata+char + LogReg (v4, augmentasi)", "threshold_default": 0.5,
           "classes": clf.classes_.tolist(), "sklearn_version": sklearn.__version__,
           "n_train": int(len(full)), "n_test": int(len(test)), "C": Cb, "class_weight": str(cwb)},
          open("model_info.json", "w"), indent=2)
dist = pd.DataFrame({"Intent": full.intent.value_counts().index, "Sebelum (v3)": [int((old.intent == i).sum()) for i in full.intent.value_counts().index],
                     "Ditambah": [int((aug.intent == i).sum()) for i in full.intent.value_counts().index],
                     "Sesudah (v4)": full.intent.value_counts().values})
rep = classification_report(yte, pte, output_dict=True, zero_division=0)
cls = pd.DataFrame([{"Intent": l, "Precision": round(rep[l]["precision"], 2), "Recall": round(rep[l]["recall"], 2), "F1": round(rep[l]["f1-score"], 2), "Support": int(rep[l]["support"])} for l in best.classes_])
ba = pd.DataFrame([
  {"Metrik": "CV macro-F1 (5-fold, data latih masing-masing)", "Sebelum (v3)": round(f1_score(yold, cvp_old, average="macro"), 3), "Sesudah (v4)": round(cv_f1, 3)},
  {"Metrik": "Test macro-F1 (60 baris lama)", "Sebelum (v3)": round(f1_score(yte, oldm.predict(Xte), average="macro"), 3), "Sesudah (v4)": round(te_f1, 3)},
  {"Metrik": "Test akurasi (60 baris lama)", "Sebelum (v3)": round(accuracy_score(yte, oldm.predict(Xte)), 3), "Sesudah (v4)": round(te_acc, 3)},
  {"Metrik": "Regresi tabel masalah benar & conf>=0.5 (dari 7)", "Sebelum (v3)": int(sum((p == y and c >= .5) for p, y, c in zip(reg_old_pred[:7], reg.intent[:7], reg_old_conf[:7]))), "Sesudah (v4)": n_tab_ok},
  {"Metrik": f"Regresi kalimat baru benar & conf>=0.5 (dari {len(bar)})", "Sebelum (v3)": int(sum((p == y and c >= .5) for p, y, c in zip(reg_old_pred[7:], reg.intent[7:], reg_old_conf[7:]))), "Sesudah (v4)": n_bar_ok},
])
snip = ["## Distribusi Data Intent (v3 -> v4)\n", md(dist), "\n\n## Perbandingan Sebelum vs Sesudah\n", md(ba),
        f"\n\n**Konfigurasi:** TF-IDF kata (1-2) + char_wb (2-5) + LogisticRegression, `C={Cb}`, `class_weight={cwb}`. Dipilih dari CV, bukan dari test.\n",
        "\n## Tuning (CV 5-fold pada data latih v4)\n", md(tune),
        "\n\n## Classification Report (test 60 baris lama)\n", md(cls),
        "\n\n## Hasil Uji Regresi\n", md(regdf[["text", "intent", "pred_lama", "conf_lama", "pred_baru", "conf_baru", "benar_baru(>=0.5)"]].rename(columns={"intent": "seharusnya"})),
        "\n\n## Uji 10 Pertanyaan Out-of-Scope Lama\n", md(oosdf),
        f"\n\n## Paritas Model Lite\n\n{len(par)} kalimat, mismatch intent: {mis}, selisih probabilitas maksimum: {mx:.2e}. Ukuran `intent_model_lite.json.gz`: {size_kb:.1f} KB.\n"]
open("readme_eval_snippets.md", "w", encoding="utf-8").write("\n".join(snip))
regdf.to_csv("hasil_regresi.csv", index=False)
print("SELESAI")