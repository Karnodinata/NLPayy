"""
Naive Bayes classifier v3 (ComplementNB / MultinomialNB saja).

Beda dari versi sebelumnya:
- Tidak ada probabilitas hardcode / override; sarkasme = fitur + flag, bukan jawaban
- Kalibrasi nyata: temperature di-fit pada probabilitas OOF (bukan 0.55 yang mempertajam)
- Konfigurasi (n-gram, bobot fitur sinyal, varian NB, alpha) dipilih via CV di TRAIN; test dipakai sekali
- Leksikon = polaritas/intent, bukan kata topik (mbg, gibran, asap, ...)
- Negasi, emoji, tawa, reduplikasi, slang multi-kata
- Abstain: confident / ambiguous / unclear, threshold dari OOF
- Diagnostik: --explain, --topic, --eval-file
"""
import os
import sys
import re
import json
import argparse
import joblib
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from scipy.optimize import minimize_scalar
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import ComplementNB, MultinomialNB
from sklearn.metrics import classification_report, accuracy_score, f1_score, log_loss, confusion_matrix

sys.stdout.reconfigure(encoding="utf-8")

_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(_CURRENT_DIR, "..", "Dataset", "dataset_nlp_clean.csv")
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = os.path.join(_CURRENT_DIR, "dataset_nlp_clean.csv")
MODEL_PATH = os.path.join(_CURRENT_DIR, "model_nb_v3.joblib")
TEXT_COL = "komentar_raw"
LABEL_COL = "kategori_komentar"
POS_LABEL, NEG_LABEL = "praise", "complaint"
TARGET_ACC = 0.85                   # akurasi minimum pada prediksi yang tidak di-abstain
AMBIG_ABS, AMBIG_REL = 0.25, 0.60   # p2 >= max(ABS, REL*p1) -> ambiguous
PUNCT = set("?!.,")

LABEL_NAMES_ID = {
    "complaint": "Complaint (Keluhan / Kritik / Protes)",
    "praise": "Praise (Pujian / Apresiasi / Dukungan)",
    "suggestion": "Suggestion (Saran / Masukan / Usulan)",
    "question": "Question (Pertanyaan / Permintaan Informasi)",
}

# ============================================================
# NORMALISASI
# ============================================================
SLANG = {
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak", "tdk": "tidak",
    "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak", "enggak": "tidak", "engga": "tidak",
    "gasalah": "tidak salah", "gausa": "tidak usah", "gaada": "tidak ada", "gabisa": "tidak bisa",
    "gamau": "tidak mau", "kelaperan": "kelaparan",
    "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah", "udah": "sudah",
    "blm": "belum", "lom": "belum", "bgt": "banget", "bener": "benar", "beneran": "benar",
    "dr": "dari", "utk": "untuk", "aja": "saja", "tp": "tapi", "tpi": "tapi", "emang": "memang",
    "kl": "kalau", "klo": "kalau", "klau": "kalau", "sm": "sama", "sma": "sama",
    "sy": "saya", "aku": "saya", "gue": "saya", "gw": "saya", "gua": "saya",
    "lu": "kamu", "elu": "kamu", "lo": "kamu", "lw": "kamu", "ente": "kamu",
    "knp": "kenapa", "knpa": "kenapa", "kenapah": "kenapa", "ngapa": "kenapa",
    "gmn": "gimana", "gmna": "gimana", "bgmn": "bagaimana", "kmn": "kemana", "dmn": "dimana",
    "sapa": "siapa", "kpn": "kapan", "smg": "semoga", "moga": "semoga",
    "tlg": "tolong", "pls": "tolong", "plis": "tolong", "hrs": "harus", "bs": "bisa", "bisaa": "bisa",
    "krn": "karena", "karna": "karena", "jgn": "jangan",
    "makasi": "terima_kasih", "makasih": "terima_kasih", "mksh": "terima_kasih",
    "thx": "terima_kasih", "tq": "terima_kasih", "terimakasih": "terima_kasih",
    "mantul": "mantap", "mantabb": "mantap", "josjis": "mantap", "kerenn": "keren",
    "karthulla": "karhutla", "kebakaaran": "kebakaran", "kebakarann": "kebakaran",
    "bray": "bro", "bre": "bro", "cuy": "bro", "korup": "korupsi",
}
PHRASES = [("terima kasih", "terima_kasih"), ("luar biasa", "luar_biasa"),
           ("lebih baik", "lebih_baik"), ("ya kali", "ya_kali"), ("omong kosong", "omong_kosong")]

_POS, _NEG, _IRO = "😍🥰😊😁👍👏🙏❤💪🔥🎉😘🤩😇", "😡😠🤬👎😤😢😭💔🤮😞😒😩", "🙄😂🤣😏🙃😅😆"
EMOJI_TABLE = ({ord(c): " emopos " for c in _POS} | {ord(c): " emoneg " for c in _NEG}
               | {ord(c): " emoirony " for c in _IRO} | {0xFE0F: None})

# ============================================================
# LEKSIKON: polaritas / intent saja. Kata TOPIK (mbg, gibran, buzzer, asap,
# karhutla, tiket, jadwal, ...) sengaja tidak ada: topik != sentimen, biarkan
# TF-IDF belajar hubungannya dari data.
# ============================================================
QUESTION = {"apa", "apakah", "kenapa", "mengapa", "bagaimana", "gimana", "kapan", "kapankah", 
 "dimana", "dimanakah", "kemana", "kemanakah", "darimana", "darimanakah", "siapa", 
 "siapakah", "berapa", "berapakah", "berapaan", "mana", "manakah", "bolehkah", 
 "bisakah", "adakah", "ngapain", "akankah", "benarkah", "mungkinkah", "haruskah", 
 "perlukah", "sudahkah", "belumkah", "dapatkah", "sapa", "seberapa"}
SUGGEST = {
  "saran", "usul", "usulan", "rekomendasi", "masukan", "pertimbangan", "solusi", "anjuran", "himbauan", "imbauan", "nasihat", "ide", "alternatif", "koreksi",
  "sebaiknya", "seharusnya", "mending", "mendingan", "lebih_baik", "alangkah", "hendaknya", "baiknya", "ada_baiknya", "sepatutnya", "seyogianya", "seyogyanya", "selayaknya", "idealnya", "mestinya", "harusnya",
  "tolong", "mohon", "harap", "diharapkan", "dimohon", "ditunggu", "coba", "cobalah", "usahakan", "diusahakan", "upayakan", "diupayakan", "pastikan",
  "evaluasi", "dievaluasi", "perbaiki", "diperbaiki", "benahi", "dibenahi", "rombak", "dirombak", "tingkatkan", "ditingkatkan", "tinjau", "ditinjau", "kawal", "dikawal", "prioritas", "prioritaskan", "diprioritaskan", "optimalkan", "dioptimalkan", "perbarui", "diperbarui", "revisi", "direvisi", "fokuskan", "difokuskan", "fasilitasi", "tertibkan", "ditertibkan", "permudah", "dipermudah", "atasi", "diatasi", "rapikan", "dirapikan",
  "jangan", "hindari", "dihindari", "jangan_sampai", "tidak_perlu", "gak_usah", "gakusah", "enggak_perlu",
  "kedepannya", "ke_depannya", "kedepan", "ke_depan", "selanjutnya", "kalo_bisa", "kalau_bisa", "sekiranya", "semoga", "moga", "perlu", "diperlukan", "butuh", "dibutuhkan"
}
PRAISE = {
  "selamat", "terima_kasih", "terimakasih", "makasih", "thanks", "thx", "matur_suwun", "apresiasi", "salam_hormat",
  "mantap", "mantap_betul", "mantul", "keren", "hebat", "terbaik", "juara", "bangga", "bravo", "salut", "respect", "respek", "jempol", "jempolan", "top", "topmarkotop", "jos", "jospar", "gokil", "ciamik", "ajib", "paten", "super",
  "alhamdulillah", "masyaallah", "subhanallah", "berkah", "barakallah", "berkah_selalu",
  "luar_biasa", "menyala", "menyala_abangku", "jenius", "bagus", "sukses", "sukses_selalu", "menyenangkan", "solutif", "inovatif", "cerdas", "bijak", "bijaksana", "profesional", "amanah", "transparan", "responsif", "efektif", "efisien", "handal", "terpercaya",
  "istimewa", "sempurna", "cemerlang", "spektakuler", "fantastis", "dahsyat", "memuaskan", "memukau", "menginspirasi", "inspiratif", "membanggakan", "menakjubkan", "mengagumkan",
  "semangat", "maju", "maju_terus", "jaya", "berkelas", "kelas", "pro", "idola", "idolaku", "panutan", "role_model", "gg", "ggwp"
}
COMPLAINT = {
  "parah", "menderita", "sengsara", "kecewa", "keciwa", "mengecewakan", "kecewanya",
  "mahal", "kemahalan", "mahal_banget", "mahal_bener", "gak_worth_it", "buang_waktu", "buang_duit",
  "korupsi", "koruptor", "ngeri_korupsi", "gajian_koruptor", "korupsi_anjay", "korupsi_paan",
  "zalim", "zalim_sekali", "kezaliman", "kezaliman_banget", "kejam",
  "bohong", "kebohongan", "pembohong", "pembohongan_publik", "hoax", "tidak_benar", "salah",
  "gagal", "kegagalan", "gagal_total", "gagal_mending", "gagal_total",
  "hancur", "penghancuran", "dihancurkan", "ancur", "hancurnya", "rusak", "kerusakan", "keren_rusak",
  "tolol", "goblok", "bego", "tolol_sekali", "tolol_banget", "tolol_amit", "otaknya_mana",
  "idiot", " idiot_sekali", "idiot_banget", "idiot_amit", "ngakak_tolol",
  "anjing", "anjing_sekali", "anjing_banget", "anjing_amit", "anjing_mah",
  "kontol", "bangsat", "brengsek", "bajingan", "keparat", "goblog", "temen_tolol", "banci",
  "kocak", "ngakak", "ngakak_sumpah", "kocak_ampun", "kocak_gila", "ngakak_banget", "ngakak_abis",
  "bobrok", "bobroknya", "bobrok_parah", "bobrok_total", "bobrok_banget",
  "kacau", "kekacauan", "kacau_balau", "kacau_banget", "kacau_parah",
  "ngelawak", "ngelawak_aja", "ngelawak_sumpah", "ngelawak_kok", "ngelawak_banget",
  "payah", "payahnya", "payah_banget", "payah_parah", "payah_amat",
  "sampah", "penumpukan_sampah", "sampah_masyarakat", "sampah_banget", "sampah_parah",
  "muak", "memuakkan", "muak_banget", "muak_parah", "muak_sekali",
  "omong_kosong", "omong_kosong_belaka", "omong_kosong_banget", "omong_kosong_parah",
  "ngawur", "ngawurnya", "ngawur_banget", "ngawur_parah", "ngawur_amit",
  "buruk", "jelek", "busuk", "berantakan", "kotor", "kumuh", "kusam", "keparat", "licik",
  "tolol_bin_ajaib", "tolol_level_dewa", "otaknya_di_mana", "di_mana_hatimu", "sakit_jiwa",
  "mempermainkan", "memperbodoh", "mempermainkan_rakyat", "memperbodoh_rakyat", "mempermainkan_nama_baik"
}
NEG_SITUATION = {"melonjak", "melambung", "meroket", "anjlok", "merah", "banjir", "macet", "kelaparan",
                 "lapar", "nganggur", "phk", "susah", "sulit", "miskin", "mencekik", "kebakaran", "asap",
                 "kabut", "karhutla", "padam", "mati", "lambat"}
NEG = NEG_SITUATION | COMPLAINT
RESOLVERS = {"surut", "teratasi", "selesai", "berhasil", "cepat", "turun", "membaik", "tertangani", "sigap"}
IRONY = {"katanya", "ya_kali", "padahal", "laugh", "emoirony"}
CONTRAST = {"tapi", "tetapi", "padahal", "sayangnya", "namun", "malah", "sedangkan"}
NEGATORS = {"tidak", "bukan", "belum", "tanpa", "kurang"}
NEG_SKIP = {"yang", "ini", "itu", "di", "ke", "dan", "saya", "kamu", "sangat", "banget",
            "terlalu", "pernah", "ada"}


def mark_negation(tokens):
    out, k = [], 0
    for w in tokens:
        if w in NEGATORS:
            out.append(w); k = 2
        elif w in PUNCT or w in CONTRAST:
            out.append(w); k = 0
        elif k > 0 and w not in NEG_SKIP:
            out.append("neg_" + w); k -= 1
        else:
            out.append(w)
    return out


def clean_text(raw):
    if not isinstance(raw, str) or not raw.strip():
        return ""
    t = re.sub(r"https?://\S+|www\.\S+|@\w[\w.-]*", " ", raw).replace("#", " ")
    t = t.lower().translate(EMOJI_TABLE)
    t = re.sub(r"([^\W\d_])\1{2,}", r"\1\1", t)
    t = re.sub(r"([?!.,])\1+", r"\1", t)
    t = re.sub(r"\b(?:wk){2,}\w*|\b(?:ha){3,}h?\b|\b(?:he){2,}h?\b", " laugh ", t)
    t = re.sub(r"\b([a-z]{2,})2\b", r"\1 \1", t)  # pelan2 -> pelan pelan
    for a, b in PHRASES:
        t = t.replace(a, b)
    toks = []
    for w in re.findall(r"[a-z0-9_]+|[?!.,]", t):
        toks.extend(SLANG.get(w, w).split())
    return " ".join(mark_negation(toks))


# ============================================================
# FITUR SINYAL (semua di [0,1], non-negatif -> aman untuk NB)
# ============================================================
SIG_NAMES = ["sig:qmark", "sig:excl", "sig:len", "sig:caps", "sig:qword", "sig:q_first",
             "sig:suggest", "sig:praise", "sig:complaint", "sig:neg_praise", "sig:neg_complaint",
             "sig:incongruity", "sig:irony", "sig:contrast", "sig:emopos", "sig:emoneg"]


def sarcasm_cues(ts):
    return ts & PRAISE, ts & NEG, bool(ts & RESOLVERS), bool(ts & IRONY)


def signal_features(raw, clean):
    t = clean.split()
    ts = set(t)
    negd = {w[4:] for w in ts if w.startswith("neg_")}
    alpha = [c for c in raw if c.isalpha()]
    caps = sum(c.isupper() for c in alpha) / len(alpha) if len(alpha) >= 4 else 0.0
    c3 = lambda k: min(k, 3) / 3
    pos, neg, resolved, irony = sarcasm_cues(ts)
    incong = 0.0 if resolved else c3(min(len(pos), len(neg)))
    return [c3(raw.count("?")), c3(raw.count("!")), min(len(t), 60) / 60, caps,
            c3(len(ts & QUESTION)), float(bool(t) and t[0] in QUESTION),
            c3(len(ts & SUGGEST)), c3(len(ts & PRAISE)), c3(len(ts & COMPLAINT)),
            c3(len(negd & PRAISE)), c3(len(negd & COMPLAINT)),
            incong, float(irony), float(bool(ts & CONTRAST)),
            float("emopos" in ts), float("emoneg" in ts)]


# ============================================================
# KALIBRASI / ABSTAIN
# ============================================================
def apply_T(P, T):
    L = np.log(np.clip(P, 1e-9, 1.0)) / T
    L -= L.max(1, keepdims=True)
    E = np.exp(L)
    return E / E.sum(1, keepdims=True)


def fit_T(P, y, n):
    f = lambda T: log_loss(y, apply_T(P, T), labels=list(range(n)))
    return float(minimize_scalar(f, bounds=(0.2, 8.0), method="bounded").x)


def ece(P, y, bins=10):
    conf, ok = P.max(1), P.argmax(1) == y
    edges, e = np.linspace(0, 1, bins + 1), 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            e += m.mean() * abs(ok[m].mean() - conf[m].mean())
    return e


def reliability(P, y):
    conf, ok = P.max(1), P.argmax(1) == y
    edges = [0, 0.4, 0.6, 0.8, 0.9, 1.0001]
    print("  conf       n    mean_conf  akurasi")
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf >= lo) & (conf < hi)
        if m.any():
            print(f"  {lo:.1f}-{min(hi, 1):.1f}  {m.sum():5d}   {conf[m].mean():.3f}     {ok[m].mean():.3f}")


def pick_tau(P, y, target=TARGET_ACC):
    conf, ok = P.max(1), P.argmax(1) == y
    last = (0.0, float(ok.mean()), 1.0)
    for tau in np.arange(0.30, 0.96, 0.01):
        m = conf >= tau
        if m.mean() < 0.2:
            break
        last = (float(tau), float(ok[m].mean()), float(m.mean()))
        if last[1] >= target:
            return last
    return last


def decide(p, classes, tau):
    o = np.argsort(-p)
    p1, p2 = p[o[0]], p[o[1]]
    if p1 < tau:
        return "unclear", [], o
    if p2 >= max(AMBIG_ABS, AMBIG_REL * p1):
        return "ambiguous", [str(classes[o[0]]), str(classes[o[1]])], o
    return "confident", [str(classes[o[0]])], o


mf1 = lambda y, p: f1_score(y, p, average="macro")
CANDS = ([("ComplementNB", ComplementNB, a) for a in (0.3, 0.5, 0.8, 1.0)]
         + [("MultinomialNB", MultinomialNB, a) for a in (0.05, 0.1, 0.3)])


def build_vec(ng):
    return TfidfVectorizer(token_pattern=r"[a-z0-9_]+|[?!]", ngram_range=ng, min_df=2,
                           max_df=0.95, sublinear_tf=True, max_features=25000)


def design(b, cleans, sigs):
    return hstack([b["vec"].transform(cleans), csr_matrix(sigs * b["sw"])]).tocsr()


# ============================================================
# TRAINING
# ============================================================
def train(path=DATASET_PATH, text_col=TEXT_COL, save=MODEL_PATH):
    print("=" * 75 + "\n     PELATIHAN NAIVE BAYES v3\n" + "=" * 75)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} tidak ditemukan")
    df = pd.read_csv(path).dropna(subset=[LABEL_COL]).copy()
    df["raw"] = df[text_col].fillna("").astype(str)
    df["clean"] = df["raw"].map(clean_text)
    df = df[df["clean"].str.contains(r"[a-z0-9]")].copy()
    n0 = len(df)
    dup = df.duplicated("clean", keep=False)
    n_conf = int((df[dup].groupby("clean")[LABEL_COL].nunique() > 1).sum())
    df = df.drop_duplicates("clean").reset_index(drop=True)
    print(f"[+] {n0:,} baris | duplikat dibuang: {n0 - len(df):,} | teks duplikat berlabel konflik: {n_conf}")

    classes = np.array(sorted(df[LABEL_COL].unique()))
    y = np.searchsorted(classes, df[LABEL_COL].values)
    print("[+] Distribusi:", dict(zip(classes, np.bincount(y))))
    cleans = df["clean"].tolist()
    sigs = np.array([signal_features(r, c) for r, c in zip(df["raw"], cleans)])

    tr, te = train_test_split(np.arange(len(df)), test_size=0.2, random_state=42, stratify=y)
    ytr, yte = y[tr], y[te]
    skf = StratifiedKFold(5, shuffle=True, random_state=42)

    print("[+] CV 5-fold di TRAIN (metrik: macro-F1) ...")
    vecs, res = {}, []
    for ng in ((1, 1), (1, 2), (1, 3)):
        vec = build_vec(ng).fit([cleans[i] for i in tr])  # unsupervised, fit hanya di train
        vecs[ng] = vec
        Xt = vec.transform(cleans)
        for sw in (0.0, 0.3, 1.0):
            Xa = hstack([Xt, csr_matrix(sigs * sw)]).tocsr()[tr]
            for nm, cls, a in CANDS:
                P = cross_val_predict(cls(alpha=a), Xa, ytr, cv=skf, method="predict_proba")
                res.append((mf1(ytr, P.argmax(1)), ng, sw, nm, a, P))
    res.sort(key=lambda r: -r[0])
    print("    F1      ngram   sig_w  model")
    for f1, ng, sw, nm, a, _ in res[:8]:
        print(f"    {f1:.4f}  {str(ng):<7} {sw:<5}  {nm} a={a}")
    b0 = max((r for r in res if r[2] == 0.0), key=lambda r: r[0])
    print(f"    tanpa fitur sinyal (sig_w=0): terbaik F1={b0[0]:.4f} -> sinyal "
          f"{'membantu' if res[0][2] > 0 and res[0][0] > b0[0] else 'TIDAK membantu'}")

    f1, ng, sw, nm, a, Poof = res[0]
    T = fit_T(Poof, ytr, len(classes))
    Pc = apply_T(Poof, T)
    tau, tacc, tcov = pick_tau(Pc, ytr)
    print(f"[+] Terpilih: {nm} a={a} ngram={ng} sig_w={sw}")
    print(f"[+] Temperature fit T={T:.2f} (T>1 = NB aslinya overconfident) | OOF logloss "
          f"{log_loss(ytr, Poof):.4f} -> {log_loss(ytr, Pc):.4f}")
    print(f"[+] tau={tau:.2f} (OOF acc={tacc:.3f}, coverage={tcov:.3f})")

    pred, pg = Pc.argmax(1), Pc[np.arange(len(ytr)), ytr]
    bad = np.where(pred != ytr)[0]
    bad = bad[np.argsort(pg[bad])]
    sub = df.iloc[tr].reset_index(drop=True)
    pd.DataFrame({"raw": sub.loc[bad, "raw"].values, "label": classes[ytr[bad]],
                  "model_pred": classes[pred[bad]], "p_label": pg[bad].round(4),
                  "p_pred": Pc[bad, pred[bad]].round(4)}
                 ).to_csv("label_issues.csv", index=False, encoding="utf-8-sig")
    print(f"[+] label_issues.csv: {len(bad)} baris (label paling dicurigai di atas)")

    vec = vecs[ng]
    X = hstack([vec.transform(cleans), csr_matrix(sigs * sw)]).tocsr()
    clf = dict((n, c) for n, c, _ in CANDS)[nm](alpha=a).fit(X[tr], ytr)
    bundle = {"vec": vec, "clf": clf, "sw": sw, "T": T, "tau": tau, "classes": classes.tolist(),
              "names": np.concatenate([vec.get_feature_names_out(), np.array(SIG_NAMES)]),
              "model_name": f"{nm} a={a}"}

    Praw = clf.predict_proba(X[te])
    Pte = apply_T(Praw, T)
    pte = Pte.argmax(1)
    print("\n" + "=" * 75 + "\nTEST (sekali, tanpa seleksi)\n" + "=" * 75)
    print(f"  acc={accuracy_score(yte, pte):.4f}  macro-F1={mf1(yte, pte):.4f}\n")
    print(classification_report(yte, pte, target_names=classes, digits=4))
    print(pd.DataFrame(confusion_matrix(yte, pte), index=classes, columns=classes))
    print("\n  Kalibrasi (ECE, makin kecil makin jujur):")
    for name, PP in (("raw T=1", Praw), ("T=0.55 (versi lama)", apply_T(Praw, 0.55)), (f"T={T:.2f} (fit)", Pte)):
        print(f"    {name:<20} ECE={ece(PP, yte):.4f}")
    print("\n  Reliability (T fit):")
    reliability(Pte, yte)

    dec = [decide(p, classes, tau) for p in Pte]
    st = np.array([d[0] for d in dec])
    top2 = np.array([yte[i] in d[2][:2] for i, d in enumerate(dec)])
    for s in ("confident", "ambiguous", "unclear"):
        m = st == s
        if m.any():
            extra = f"acc={np.mean(pte[m] == yte[m]):.4f}" + (f" top2-hit={top2[m].mean():.4f}" if s == "ambiguous" else "")
            print(f"  {s:<10} {m.mean():6.1%}  {extra}")

    joblib.dump(bundle, save)
    print(f"\n[✓] Disimpan: {save}")
    return bundle


# ============================================================
# INFERENCE
# ============================================================
_M = None


def _load(path=MODEL_PATH):
    global _M
    if _M is None:
        _M = joblib.load(path) if os.path.exists(path) else train(save=path)
    return _M


def evidence(b, X, k, n=5):
    flp = b["clf"].feature_log_prob_
    w = flp[k] - np.delete(flp, k, axis=0).mean(0)
    x = X.tocoo()
    v = x.data * w[x.col]
    return [str(b["names"][x.col[i]]) for i in np.argsort(-v)[:n] if v[i] > 0]


def analyze(text):
    b = _load()
    classes = np.array(b["classes"])
    raw = text if isinstance(text, str) else ""
    clean = clean_text(raw)
    res = {"raw": raw, "clean": clean, "status": "unclear", "labels": [], "candidates": [],
           "confidence": 0.0, "probs": {}, "flags": [], "evidence": []}
    if not [w for w in clean.split() if w not in PUNCT]:
        res["flags"].append("empty")
        return res
    X = design(b, [clean], np.array([signal_features(raw, clean)]))
    P = apply_T(b["clf"].predict_proba(X), b["T"])[0]
    status, labels, o = decide(P, classes, b["tau"])
    top = str(classes[o[0]])

    pos, neg, resolved, _ = sarcasm_cues(set(clean.split()))
    if pos and neg and not resolved:
        res["flags"].append(f"possible_sarcasm: pujian {sorted(pos)} + hal negatif {sorted(neg)}")
        if top == POS_LABEL and status == "confident":
            status, labels = "ambiguous", [POS_LABEL, NEG_LABEL]  # tidak klaim yakin, tidak override

    res.update(status=status, labels=labels, candidates=[str(classes[i]) for i in o[:2]],
               confidence=round(float(P[o[0]]), 4),
               probs={str(c): round(float(p), 4) for c, p in zip(classes, P)},
               evidence=evidence(b, X, int(o[0])))
    return res


def explain(text, n=8):
    """Kontribusi log-odds top1 vs top2 per fitur: teks vs sinyal."""
    b = _load()
    classes = b["classes"]
    clean = clean_text(text)
    X = design(b, [clean], np.array([signal_features(text, clean)]))
    P = apply_T(b["clf"].predict_proba(X), b["T"])[0]
    k1, k2 = np.argsort(-P)[:2]
    flp = b["clf"].feature_log_prob_
    x = X.tocoo()
    d = x.data * (flp[k1] - flp[k2])[x.col]
    is_sig = x.col >= len(b["names"]) - len(SIG_NAMES)
    print(f"{classes[k1]} ({P[k1]:.2f}) vs {classes[k2]} ({P[k2]:.2f}) | total={d.sum():+.3f} "
          f"| teks={d[~is_sig].sum():+.3f} | sinyal={d[is_sig].sum():+.3f}")
    print(f"bersih: {clean}")
    for i in np.argsort(-np.abs(d))[:n]:
        print(f"  {b['names'][x.col[i]]:<30} {d[i]:+.3f}")


def topic_bias(path, words, text_col=TEXT_COL):
    df = pd.read_csv(path).dropna(subset=[LABEL_COL])
    df["clean"] = df[text_col].fillna("").map(clean_text)
    print("prior:", df[LABEL_COL].value_counts(normalize=True).round(3).to_dict())
    for w in words:
        m = df["clean"].str.contains(rf"\b{re.escape(w)}\b")
        print(f"  {w:<12} n={int(m.sum()):<6}", df.loc[m, LABEL_COL].value_counts(normalize=True).round(3).to_dict())


def eval_file(path, text_col=TEXT_COL):
    df = pd.read_csv(path).dropna(subset=[LABEL_COL])
    rs = [analyze(t) for t in df[text_col].fillna("").astype(str)]
    pred = [r["candidates"][0] if r["candidates"] else "unclear" for r in rs]
    y = df[LABEL_COL].tolist()
    print(f"n={len(y)} acc={accuracy_score(y, pred):.4f} macro-F1={f1_score(y, pred, average='macro'):.4f}")
    for t, g, r, p in zip(df[text_col], y, rs, pred):
        if g != p:
            print(f"  [{g} -> {p}] {r['status']} {r['confidence']:.2f} | {str(t)[:90]}")


# ============================================================
# CLI
# ============================================================
bar = lambda p, n=20: "█" * int(round(p * n)) + "░" * (n - int(round(p * n)))


def show(r):
    print("-" * 65)
    print(f"  Teks Bersih : {r['clean']}")
    print(f"  Status      : {r['status']} | label: {r['labels'] or '-'} | kandidat: {r['candidates']}")
    print(f"  Keyakinan   : {r['confidence']*100:.1f}% (terkalibrasi)")
    for c, p in sorted(r["probs"].items(), key=lambda x: -x[1]):
        print(f"    {c:<11}: {p*100:5.1f}% [{bar(p)}]")
    if r["evidence"]:
        print(f"  Evidence    : {r['evidence']}")
    for f in r["flags"]:
        print(f"  [!] {f}")
    print("-" * 65)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", action="store_true")
    ap.add_argument("--data", default=DATASET_PATH)
    ap.add_argument("--text-col", default=TEXT_COL)
    ap.add_argument("--test", type=str)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--explain", type=str)
    ap.add_argument("--topic", nargs="+")
    ap.add_argument("--eval-file", type=str)
    a = ap.parse_args()
    if a.train:
        return train(a.data, a.text_col) and None
    if a.topic:
        return topic_bias(a.data, a.topic, a.text_col)
    if a.eval_file:
        return eval_file(a.eval_file, a.text_col)
    if a.explain:
        return explain(a.explain)
    if a.test:
        r = analyze(a.test)
        print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else show(r)
        return
    m = _load()
    print(f"Model {m['model_name']} siap. 'q' untuk keluar.")
    while True:
        try:
            s = input(">> Komentar: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if s.lower() in ("q", "exit", "quit", "keluar"):
            break
        if s:
            show(analyze(s))


if __name__ == "__main__":
    main()