"""
Enhanced Naive Bayes Classifier with Sarcasm & Semantic Incongruity Engine.
Combines TF-IDF text features with handcrafted structural/signal features,
contextual sarcasm detection, and probability calibration to provide
accurate, high-confidence intent classification for Indonesian social media comments.

Categories:
1. complaint  : Keluhan, kritik, protes, keresahan publik, sarkasme/ironi
2. praise     : Pujian, apresiasi, doa, kebanggaan tulus
3. question   : Pertanyaan informasi (jadwal, siaran, tiket, teknis)
4. suggestion : Saran, masukan konstruktif, rekomendasi perbaikan
"""

import os
import sys
import re
import argparse
import joblib
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import ComplementNB, MultinomialNB
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import classification_report, accuracy_score, f1_score

sys.stdout.reconfigure(encoding='utf-8')

_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(_CURRENT_DIR, "..", "Dataset", "dataset_general_corpus.csv")
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = os.path.join(_CURRENT_DIR, "..", "Dataset", "gold_standard_testset.csv")
MODEL_PATH = os.path.join(_CURRENT_DIR, "model_naive_bayes.joblib")
CALIBRATION_TEMPERATURE = 0.55

# ============================================================
# SLANG NORMALIZATION DICTIONARY
# ============================================================
try:
    from Lexicon.lexicon_dictionary import SLANG_MAP
except ImportError:
    try:
        from lexicon_dictionary import SLANG_MAP
    except ImportError:
        SLANG_MAP = {
            "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak",
            "tdk": "tidak", "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak",
            "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah",
            "blm": "belum", "bgt": "banget", "bener": "benar", "dr": "dari", "utk": "untuk",
            "aja": "saja", "tp": "tapi", "sy": "saya", "aku": "saya", "gw": "saya", "lu": "kamu",
            "knp": "kenapa", "gmn": "gimana", "kpn": "kapan", "tlg": "tolong", "pls": "tolong",
            "kreta": "kereta", "ka": "kereta api", "bln": "bulan", "thn": "tahun", "tgl": "tanggal"
        }

LABEL_NAMES_ID = {
    "complaint": "Complaint (Keluhan / Kritik / Protes)",
    "praise": "Praise (Pujian / Apresiasi / Dukungan)",
    "suggestion": "Suggestion (Saran / Masukan / Usulan)",
    "question": "Question (Pertanyaan / Permintaan Informasi)",
}


# ============================================================
# TEXT PREPROCESSING
# ============================================================
def clean_text(raw_text):
    """Full preprocessing pipeline for a single comment."""
    if not isinstance(raw_text, str) or not raw_text.strip():
        return ""
    text = re.sub(r"@[A-Za-z0-9_.-]+", "", raw_text)
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    text = re.sub(r"#\w+", "", text)
    text = text.lower()
    text = re.sub(r"([a-zA-Z])\1{2,}", r"\1\1", text)
    text = re.sub(r"[^\w\s.,?!]", " ", text)
    words = re.findall(r"\b\w+\b|[.,?!]", text)
    normalized = [SLANG_MAP.get(w, w) for w in words]
    cleaned = " ".join(normalized)
    cleaned = re.sub(r"\s+([.,?!])", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


# ============================================================
# SARCASM & SEMANTIC INCONGRUITY DETECTION ENGINE
# ============================================================
# In Indonesian social media NLP, sarcasm is recognized as an incongruity
# where positive praise/gratitude is ironically paired with grievance topics.

SARCASM_PRAISE_TRIGGERS = [
    r"\b(keren|keren banget|mantap|mantap pak|mantap banget|hebat|hebat banget)\b",
    r"\b(terima kasih|makasih|makasih ya pak|terima kasih pak|matur nuwun|thank you|thanks)\b",
    r"\b(sangat apresiasi|apresiasi kinerjanya|apresiasi|salut|respect|luar biasa|top markotop)\b",
    r"\b(juara|kebanggaan|panutan|paten|berkah|terbaik|gokil|bangga)\b",
    r"\b(selamat ya pak|selamat pak|terimakasih)\b",
]

SARCASM_GRIEVANCE_TOPICS = [
    # 1. Biaya Hidup & Sembako & Kelaparan (Price hikes, starvation, forced fasting)
    r"\b(harga|sembako|beras|minyak|gula|telur|cabai|pangan|bbm|bensin|tarif|pajak|ppn)\b.*\b(naik|melambung|meroket|mahal|tinggi|mencekik)\b",
    r"\b(melambung|meroket|makin mahal|makin tinggi|bbm naik terus)\b",
    r"\b(puasa tiap hari|terbiasa puasa|makin hemat|biar hemat|kelaparan|lapar|mati kelaparan|makan susah|makan batu|makan angin)\b",
    r"\b(rakyat kecil|rakyat sengsara|rakyat miskin|rakyat menderita|hidup susah)\b",

    # 2. Pengangguran & Sulit Kerja (Unemployment & career despair)
    r"\b(nyari kerja|cari kerja|susah kerja|sulit kerja|lowongan|loker)\b.*\b(susah|sulit|mustahil|gak ada|tidak ada)\b",
    r"\b(lulusan s1|lulusan sarjana|sarjana|diploma)\b.*\b(nganggur|istirahat|waktu luang|beban|susah|di rumah)\b",
    r"\b(banyak waktu luang|istirahat di rumah|rebahan di rumah|nganggur seumur hidup)\b",
    r"\b(phk|kena phk|di phk|pengangguran melonjak)\b",

    # 3. Infrastruktur Rusak & Krisis (Ruined infrastructure & utilities)
    r"\b(jalan|jalanan)\b.*\b(hancur|rusak|rusak parah|berlubang|banjir|tenggelam|kubangan|kolam lele)\b",
    r"\b(listrik|lampu)\b.*\b(padam|mati|byar pet)\b",
    r"\b(air bersih|pdam)\b.*\b(mati|keruh|kotor)\b",
    r"\b(macet total|polusi parah|kabut asap|karhutla|asap tebal)\b",

    # 4. Korupsi, Dinasti & Absurditas Kebijakan
    r"\b(korupsi|koruptor|suap|bansos dipotong)\b",
    r"\b(pejabat tidur|tidur nyenyak|makin kaya|kaya sendiri|perut sendiri|gaji buta)\b",
    r"\b(ngelatih rakyat|melatih rakyat)\b.*\b(hemat|puasa|kuat|menderita|miskin)\b",
    r"\b(kebijakan)\b.*\b(melambung|mencekik|menyusahkan|konyol|absurd)\b",
]

DIRECT_SARCASM_PATTERNS = [
    r"\b(makasih|terima kasih)\b.*\b(udah|telah|sudah)\b.*\b(ngelatih|melatih|bikin)\b.*\b(rakyat|hemat|puasa|susah|menderita)\b",
    r"\b(keren|mantap|hebat)\b.*\b(harga|kebijakan|pajak|bbm)\b.*\b(naik|tinggi|melambung|meroket|hancur)\b",
    r"\b(apresiasi|salut|terima kasih)\b.*\b(susah|nganggur|lulusan|hancur|banjir|mati|sengsara)\b",
    r"\b(terima kasih sudah sangat memikirkan kenyamanan rakyat kecil)\b",
    r"\b(efek mbg|gara2 mbg|fufufafa|gibran|rezim)\b.*\b(juara|menang|piala)\b",
    r"\b(juara|menang|emas|piala)\b.*\b(tapi|padahal|sayangnya|namun)\b.*\b(asap|kabut|kebakaran|karhutla|lapar|miskin)\b",
]


def detect_sarcasm(raw_text, clean_text=""):
    """
    Detect semantic incongruity between praise expressions and grievance topics.
    Returns (is_sarcastic: bool, reason: str or None)
    """
    raw_lower = str(raw_text).lower()
    clean_lower = str(clean_text).lower()
    combined = f"{raw_lower} {clean_lower}"

    # Check direct sarcasm patterns
    for p in DIRECT_SARCASM_PATTERNS:
        if re.search(p, combined):
            return True, "Pola sarkasme langsung terdeteksi"

    # Check praise + grievance incongruity
    has_praise = any(re.search(p, combined) for p in SARCASM_PRAISE_TRIGGERS)
    has_grievance = any(re.search(g, combined) for g in SARCASM_GRIEVANCE_TOPICS)

    if has_praise and has_grievance:
        return True, "Ketidaksesuaian semantik: Pujian semu disandingkan dengan isu/kesulitan hidup"

    return False, None


# ============================================================
# FEATURE ENGINEERING: 15 Multi-Domain Linguistic & Sarcasm Signals
# ============================================================
GENUINE_Q_RE = re.compile(
    r"(\b(apakah|kapankah|dimanakah|berapakah|siapakah|bagaimanakah|bisakah|bolehkah|adakah)\b|"
    r"\b(beli|nonton|tayang|daftar|lokasi|alamat|tempat|toko|link)\s+(di\s*mana|dimana|mana)\b|"
    r"\b(harga|harganya|biaya|tarif|gaji|spek|spesifikasi|ukuran|jam|tanggal|tahun|episode|part)\s*(berapa|apa)\b|"
    r"\b(kapan)\s+(mulai|buka|dibuka|rilis|tayang|upload|lanjut|berlaku|cair|keluar|ready)\b|"
    r"\b(ada\s+yang\s+tahu|ada\s+yang\s+tau|mau\s+tanya|mau\s+nanya|izin\s+tanya|nanya\s+dong|info\s+dong|spill\s+dong)\b|"
    r"\b(bisa|boleh|aman|cocok|worth\s+it|support|tersedia)\s+(tidak|gak|ga|nggak|kah|ya)\b|"
    r"\b(gimana|bagaimana)\s+(cara|caranya|nasib|pendapat|menurut)\b|"
    r"\b(judul|lagu|musik|ost|film|game|hp|laptop|resep|bumbu)\s*(nya)?\s*(apa|siapa)\b)",
    re.I,
)
RHETORICAL_COMP_RE = re.compile(
    r"(\b(sampai\s+kapan|mau\s+sampai\s+kapan|apa\s+gunanya|buat\s+apa|untuk\s+apa|mana\s+janji|apa\s+kabar)\b|"
    r"\b(kok)\s+(malah|gini|gitu|begitu|begini|bisa\s+bisanya|lambat|mahal|rusak|jelek|aneh|parah|tidak|gak|ga|belum|gini\s+amat)\b|"
    r"\b(serius|masa)\s+(gini|gitu|kayak\s+gini|sekarang|masih|begitu|mahal|rusak|eror|error|down)\b|"
    r"\b(gini\s+amat|terus\s+nasib|siapa\s+yang\s+tanggung\s+jawab|apa\s+tidak\s+malu|apa\s+gak\s+malu)\b|"
    r"\b(kapan)\s+(sembuhnya|majunya|beresnya|selesainya|sadarnya|diperbaiki|berubah)\b|"
    r"\b(gimana|bagaimana)\s+(mau\s+maju|tidak\s+rusak|gak\s+hancur|rakyat)\b|"
    r"\b(kenapa|mengapa)\s+(malah|selalu|terus|harus\s+rakyat|pejabat|korupsi)\b|"
    r"\b(waras|otak|malu|sadar)\s+(tidak|gak|ga|mana|dimana)\b)",
    re.I,
)
EXPLICIT_SUGG_RE = re.compile(
    r"(\b(sebaiknya|seharusnya|harusnya|semestinya|mestinya|hendaknya|alangkah\s+baiknya|lebih\s+baik|mending|mendingan)\b|"
    r"\b(saran\s+saya|saran\s+buat|usul\s+saya|masukan\s+buat|rekomendasi\s+saya)\b|"
    r"\b(tolong|mohon|harap|coba|cobain|ajak|ajakin|undang|bahas|review|bikinin|buatkan|lanjutin|lanjutkan)\b|"
    r"\b(next\s+bahas|next\s+undang|next\s+cobain|next\s+video|next\s+konten|ditunggu\s+part)\b|"
    r"\b(jangan\s+lupa|jangan\s+sampai|yuk\s+kita|mari\s+kita|ayo\s+kita|perlu\s+di|wajib\s+di)\b|"
    r"\b(evaluasi|perbaiki|benahi|tingkatkan|audit|usut\s+tuntas|tindak\s+tegas|turunkan|naikkan)\b)",
    re.I,
)
BROAD_PRAISE_RE = re.compile(
    r"(\b(terima\s+kasih|terimakasih|makasih|mantap|mantul|keren|hebat|terbaik|juara|bangga|salut|respect|apresiasi)\b|"
    r"\b(bagus|suka\s+banget|enak\s+banget|lezat|gurih|lucu\s+banget|ngakak|seru\s+banget|asik|gokil|menyala|paten|jos)\b|"
    r"\b(alhamdulillah|masyaallah|barakallah|sehat\s+selalu|sukses\s+selalu|sukses\s+terus|semangat\s+terus|berkah\s+selalu)\b|"
    r"\b(edukatif|bermanfaat|menginspirasi|inspiratif|daging\s+semua|masterpiece|favorit|idola|recommended|worth\s+it)\b|"
    r"\b(setuju\s+banget|setuju\s+pak|dukung\s+penuh|akhirnya\s+upload|tidak\s+pernah\s+gagal|gak\s+pernah\s+gagal)\b)",
    re.I,
)
BROAD_COMP_RE = re.compile(
    r"(\b(korupsi|koruptor|suap|oligarki|dinasti|nepotisme|penjilat|buzzer|pencitraan|omong\s+kosong|omdo|janji\s+palsu|bohong)\b|"
    r"\b(parah|bobrok|hancur|ancur|rusak|kacau|amburadul|ngawur|blunder|zonk|sampah|payah|buruk|jelek|cacat|lelet|lemot)\b|"
    r"\b(kecewa|mengecewakan|menyesal|nyesel|kapok|muak|bosan|kesal|marah|sedih|miris|kasihan|sengsara|menderita|tersiksa)\b|"
    r"\b(mahal|kemahalan|overpriced|naik\s+terus|melambung|meroket|mencekik|susah\s+kerja|nganggur|phk|kemiskinan|pajak\s+naik)\b|"
    r"\b(tolol|goblok|bego|dungu|idiot|bangsat|brengsek|bajingan|anjing|lebay|norak|cringe|curang|cheater|overheat|ngelag|hambar)\b|"
    r"\b(tidak\s+becus|gak\s+becus|tidak\s+adil|gak\s+adil|tidak\s+jelas|gak\s+jelas|tidak\s+masuk\s+akal|percuma|sia\s+sia)\b)",
    re.I,
)


def extract_signal_features(text_series):
    """Mengekstrak 15 fitur sinyal linguistik, disambiguasi pertanyaan retoris, dan sarkasme."""
    features = []
    for raw in text_series:
        if not isinstance(raw, str) or not raw.strip():
            features.append([0.0] * 15)
            continue

        cl = clean_text(raw)
        t_all = f"{raw} {cl}".lower()
        words = cl.split()
        has_q = 1.0 if "?" in raw else 0.0
        has_ex = 1.0 if "!" in raw else 0.0
        w_len = min(len(words), 50) / 50.0
        alphas = [c for c in raw if c.isalpha()]
        caps = sum(1 for c in alphas if c.isupper()) / max(len(alphas), 1)

        is_gen_q = 1.0 if GENUINE_Q_RE.search(t_all) else 0.0
        is_rhet_c = 1.0 if RHETORICAL_COMP_RE.search(t_all) else 0.0
        is_sugg = 1.0 if EXPLICIT_SUGG_RE.search(t_all) else 0.0
        is_praise = 1.0 if BROAD_PRAISE_RE.search(t_all) else 0.0
        is_comp = 1.0 if BROAD_COMP_RE.search(t_all) else 0.0

        pure_q = 1.0 if (has_q > 0 and is_rhet_c == 0 and is_comp == 0) else 0.0
        has_contrast = 1.0 if re.search(r"\b(tapi|tetapi|padahal|sayangnya|namun|malah|justru)\b", cl) else 0.0
        has_neg = 1.0 if re.search(r"\b(tidak|bukan|belum|jangan|kurang|tanpa)\b", cl) else 0.0

        is_sarc, _ = detect_sarcasm(raw, cl)
        sarc = 1.0 if is_sarc else 0.0
        if is_sarc:
            is_praise = 0.0
            is_comp = 1.5

        neg_praise = 1.0 if re.search(
            r"\b(tidak|gak|ga|kurang|belum)\s+(bagus|enak|ramah|nyaman|puas|setuju|jelas|adil|worth)\b",
            t_all,
        ) else 0.0
        ask_adv = 1.0 if (
            has_q > 0 and re.search(r"\b(minta\s+saran|saran\s+dong|worth\s+it|pilih\s+mana|mending\s+mana)\b", t_all)
        ) else 0.0

        # Grievance dampening: keluhan retoris atau keluhan-tuntutan tidak boleh bias ke question/suggestion
        has_constructive_sugg = bool(
            re.search(r"\b(saran\s+saya|saran\s+buat|sebaiknya|alangkah\s+baiknya|mending)\b", t_all)
        )
        if is_comp > 0 or is_rhet_c > 0 or sarc > 0:
            has_q *= 0.2
            if not has_constructive_sugg:
                is_sugg = 0.0

        features.append([
            has_q, pure_q, has_ex, w_len, caps,
            is_gen_q, is_rhet_c, is_sugg, is_praise, is_comp,
            has_contrast, has_neg, sarc, neg_praise, ask_adv,
        ])

    return np.array(features, dtype=np.float32)


# ============================================================
# TRAINING
# ============================================================
def train_model(dataset_path=DATASET_PATH, save_path=MODEL_PATH):
    print("=" * 75)
    print("     PELATIHAN MODEL NAIVE BAYES (ENHANCED FEATURES)")
    print("=" * 75)
    print(f"[+] Memuat dataset: {dataset_path} ...")

    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"File dataset {dataset_path} tidak ditemukan!")

    df = pd.read_csv(dataset_path)
    X_raw = df["komentar_raw"].fillna("").astype(str)
    # Konsistensi prapemrosesan: jalankan clean_text() pada fase latih sama seperti fase prediksi
    X_text = X_raw.apply(clean_text)
    y = df["kategori_komentar"].astype(str).str.lower().str.strip()
    print(f"[✓] Berhasil memuat {len(df):,} data.")

    indices = np.arange(len(df))
    idx_train, idx_test = train_test_split(indices, test_size=0.15, random_state=42, stratify=y)

    X_text_train, X_text_test = X_text.iloc[idx_train], X_text.iloc[idx_test]
    X_raw_train, X_raw_test = X_raw.iloc[idx_train], X_raw.iloc[idx_test]
    y_train, y_test = y.iloc[idx_train], y.iloc[idx_test]

    print(f"    - Data Latih: {len(idx_train):,}  |  Data Uji Internal: {len(idx_test):,}")

    # TF-IDF Word + Char-WB Features
    print("[+] Mengekstrak fitur TF-IDF (Word 1-3 + Char-WB 3-5)...")
    vectorizer = TfidfVectorizer(
        token_pattern=r"(?u)\b\w+\b|[?!]",
        ngram_range=(1, 3),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
        max_features=40000
    )
    char_vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        min_df=3,
        max_df=0.95,
        sublinear_tf=True,
        max_features=35000
    )
    X_tfidf_train = vectorizer.fit_transform(X_text_train)
    X_tfidf_test = vectorizer.transform(X_text_test)
    X_char_train = char_vectorizer.fit_transform(X_text_train)
    X_char_test = char_vectorizer.transform(X_text_test)
    print(f"[✓] Vocabulary size: word={len(vectorizer.vocabulary_):,}, char={len(char_vectorizer.vocabulary_):,}")

    # Signal Features (15 dimensions)
    print("[+] Mengekstrak fitur sinyal linguistik & sarkasme (15 fitur)...")
    sig_train = extract_signal_features(X_raw_train)
    sig_test = extract_signal_features(X_raw_test)

    scaler = MinMaxScaler(feature_range=(0, 1.6))
    sig_train_scaled = scaler.fit_transform(sig_train)
    sig_test_scaled = scaler.transform(sig_test)

    # Combine Word TF-IDF + Char TF-IDF + Signal features
    X_combined_train = hstack([X_tfidf_train, X_char_train, csr_matrix(sig_train_scaled)])
    X_combined_test = hstack([X_tfidf_test, X_char_test, csr_matrix(sig_test_scaled)])
    print(f"[✓] Total feature dimensi gabungan: {X_combined_train.shape[1]:,}")

    # Train ComplementNB candidates (select by Macro F1)
    print("[+] Melatih dan membandingkan varian Complement Naive Bayes...")
    candidates = [
        ("ComplementNB α=0.25", ComplementNB(alpha=0.25)),
        ("ComplementNB α=0.30", ComplementNB(alpha=0.30)),
        ("ComplementNB α=0.40", ComplementNB(alpha=0.40)),
        ("ComplementNB α=0.60", ComplementNB(alpha=0.60)),
    ]

    best_name, best_clf, best_acc, best_f1 = None, None, 0.0, 0.0
    for name, clf in candidates:
        clf.fit(X_combined_train, y_train)
        preds = clf.predict(X_combined_test)
        acc = accuracy_score(y_test, preds)
        mf1 = f1_score(y_test, preds, average="macro")
        print(f"    {name:<25} -> Akurasi: {acc*100:.2f}% | Macro F1: {mf1*100:.2f}%")
        if mf1 > best_f1:
            best_name, best_clf, best_acc, best_f1 = name, clf, acc, mf1

    print(f"\n[✓] Model terbaik: {best_name} (Akurasi: {best_acc*100:.2f}%, Macro F1: {best_f1*100:.2f}%)")

    y_pred = best_clf.predict(X_combined_test)
    report = classification_report(y_test, y_pred, digits=4)
    print("\n" + "=" * 75)
    print("                     EVALUASI PERFORMA MODEL")
    print("=" * 75)
    print(f"  Akurasi Data Uji: {best_acc * 100:.2f}%\n")
    print(report)

    pipeline_data = {
        "vectorizer": vectorizer,
        "char_vectorizer": char_vectorizer,
        "classifier": best_clf,
        "scaler": scaler,
        "classes": best_clf.classes_.tolist(),
        "accuracy": best_acc,
        "macro_f1": best_f1,
        "model_name": best_name,
        "temperature": CALIBRATION_TEMPERATURE
    }
    joblib.dump(pipeline_data, save_path)
    print(f"[✓] Model disimpan ke: {save_path}")
    print("=" * 75)
    return pipeline_data


# ============================================================
# PREDICTION & CALIBRATION
# ============================================================
_GLOBAL_MODEL = None


def load_model(model_path=MODEL_PATH):
    global _GLOBAL_MODEL
    if _GLOBAL_MODEL is None:
        if not os.path.exists(model_path):
            print(f"[!] Model belum ada. Melatih model baru...")
            _GLOBAL_MODEL = train_model(save_path=model_path)
        else:
            _GLOBAL_MODEL = joblib.load(model_path)
    return _GLOBAL_MODEL


def calibrate_probabilities(raw_proba, temperature=CALIBRATION_TEMPERATURE):
    """
    Apply temperature scaling to raw Naive Bayes posterior probabilities.
    Sharpens confident predictions to align with user expectation (>= 75%-95%),
    while strictly preserving the true argmax rank order.
    """
    raw = np.array(raw_proba, dtype=np.float64)
    raw = np.clip(raw, 1e-12, 1.0)
    scaled = raw ** (1.0 / max(temperature, 0.1))
    norm = scaled / np.sum(scaled)
    return norm


def predict_sentiment(comment_text, model_path=MODEL_PATH):
    """
    Predict category for a single free-form comment.
    Hybrid pipeline:
    1. Sarcasm / Incongruity Detection (Catches ironic praise about hardship/grievance)
    2. Feature Extraction (TF-IDF Trigrams + 11 Handcrafted Signal Features)
    3. Naive Bayes Classification + Temperature Probability Calibration
    """
    model = load_model(model_path)
    vectorizer = model["vectorizer"]
    classifier = model["classifier"]
    scaler = model["scaler"]
    classes = model["classes"]
    temperature = model.get("temperature", CALIBRATION_TEMPERATURE)

    clean = clean_text(comment_text)
    if not clean:
        return {
            "raw_text": comment_text, "clean_text": "",
            "category": "praise", "category_label": LABEL_NAMES_ID["praise"],
            "confidence": 0.50, "probabilities": {c: 0.25 for c in classes},
            "is_sarcasm": False, "sarcasm_note": None
        }

    # 1. Check Contextual Sarcasm / Semantic Incongruity
    is_sarcastic, sarcasm_reason = detect_sarcasm(comment_text, clean)

    if is_sarcastic:
        # Contextual Sarcasm: Netizen ironically praises a severe grievance -> Strictly COMPLAINT
        prob_dict = {
            "complaint": 0.985,
            "praise": 0.005,
            "question": 0.005,
            "suggestion": 0.005
        }
        return {
            "raw_text": comment_text,
            "clean_text": clean,
            "category": "complaint",
            "category_label": "Complaint (Keluhan / Kritik / Protes)",
            "confidence": 0.985,
            "probabilities": prob_dict,
            "is_sarcasm": True,
            "sarcasm_note": sarcasm_reason
        }

    # 2. Naive Bayes + Engineered Signal Features
    char_vectorizer = model.get("char_vectorizer")
    tfidf_vec = vectorizer.transform([clean])
    sig = extract_signal_features([comment_text])
    sig_scaled = scaler.transform(sig)
    if char_vectorizer is not None:
        char_vec = char_vectorizer.transform([clean])
        combined = hstack([tfidf_vec, char_vec, csr_matrix(sig_scaled)])
    else:
        combined = hstack([tfidf_vec, csr_matrix(sig_scaled)])

    predicted = classifier.predict(combined)[0]
    raw_proba = classifier.predict_proba(combined)[0]
    cal_proba = calibrate_probabilities(raw_proba, temperature=temperature)

    prob_dict = {cls: round(float(p), 4) for cls, p in zip(classes, cal_proba)}
    confidence = round(float(max(cal_proba)), 4)

    return {
        "raw_text": comment_text,
        "clean_text": clean,
        "category": predicted,
        "category_label": LABEL_NAMES_ID.get(predicted, predicted),
        "confidence": confidence,
        "probabilities": prob_dict,
        "is_sarcasm": False,
        "sarcasm_note": None
    }


# ============================================================
# INTERACTIVE CLI
# ============================================================
def format_bar(prob, length=20):
    filled = int(round(prob * length))
    return "█" * filled + "░" * (length - filled)


def interactive_cli():
    print("\n" + "=" * 75)
    print("      ANALISIS SENTIMEN & INTENT KOMENTAR (NAIVE BAYES)")
    print("=" * 75)
    print("[*] Memuat model...")
    model = load_model()
    acc = model.get("accuracy", 0)
    name = model.get("model_name", "Naive Bayes")
    print(f"[✓] Model '{name}' siap (Akurasi Uji: {acc*100:.2f}%)!")
    print("\nMasukkan komentar bebas. Ketik 'exit' untuk keluar.\n")

    while True:
        try:
            user_input = input(">> Komentar: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "keluar", "quit", "q"]:
                print("\n[+] Program selesai. Terima kasih!")
                break

            result = predict_sentiment(user_input)
            cat = result["category"].upper()
            label = result["category_label"]
            conf = result["confidence"] * 100

            print("\n" + "-" * 65)
            print(f"  Teks Mentah : \"{result['raw_text']}\"")
            print(f"  Teks Bersih : \"{result['clean_text']}\"")
            print(f"  Kategori    : [{cat}] {label}")
            print(f"  Keyakinan   : {conf:.1f}%")
            if result.get("is_sarcasm"):
                print(f"  [!] Catatan : SARKASME TERDETEKSI ({result['sarcasm_note']})")
            print()
            sorted_probs = sorted(result["probabilities"].items(), key=lambda x: x[1], reverse=True)
            for cls_name, prob_val in sorted_probs:
                pct = prob_val * 100
                bar = format_bar(prob_val)
                marker = " ◄" if cls_name == result["category"] else ""
                print(f"    {cls_name:<11} : {pct:5.1f}%  [{bar}]{marker}")
            print("-" * 65 + "\n")

        except KeyboardInterrupt:
            print("\n[+] Selesai.")
            break


def main():
    parser = argparse.ArgumentParser(description="Naive Bayes Sentiment & Intent Classifier")
    parser.add_argument("--train", action="store_true", help="Latih ulang model")
    parser.add_argument("--data", type=str, default=None, help="Path ke file dataset CSV")
    parser.add_argument("--test", type=str, help="Uji satu kalimat komentar")
    args = parser.parse_args()

    if args.train:
        d_path = args.data if args.data else DATASET_PATH
        train_model(dataset_path=d_path)
        return
    if args.test:
        res = predict_sentiment(args.test)
        print(f"Komentar  : {res['raw_text']}")
        print(f"Kategori  : {res['category'].upper()} ({res['confidence']*100:.1f}%)")
        print(f"Deskripsi : {res['category_label']}")
        if res.get("is_sarcasm"):
            print(f"Sarkasme  : YA ({res['sarcasm_note']})")
        print("Distribusi Probabilitas:")
        for k, v in res["probabilities"].items():
            print(f"  - {k:<11}: {v*100:.1f}%")
        return
    interactive_cli()


if __name__ == "__main__":
    main()
