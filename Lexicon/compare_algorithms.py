"""
Script Komparasi Multi-Model: Custom Lexicon vs Naive Bayes vs SVM vs IndoBERT.
Mengukur secara empiris:
1. Akurasi Keseluruhan (Accuracy)
2. Macro F1-Score & Weighted F1-Score
3. Latensi Inferensi rata-rata (ms per sampel)
4. Breakdown performa per kelas (Complaint, Praise, Question, Suggestion)
"""

import os
import sys
import time
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, accuracy_score, f1_score, cohen_kappa_score

sys.stdout.reconfigure(encoding="utf-8")

# Setup path direktori
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
NAIVE_BAYES_DIR = os.path.join(PROJECT_ROOT, "NaiveBayes")
SVM_DIR = os.path.join(PROJECT_ROOT, "SVM")
INDOBERT_DIR = os.path.join(PROJECT_ROOT, "IndoBERT")

DATASET_PATH = os.path.join(PROJECT_ROOT, "Dataset", "gold_standard_testset.csv")
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = os.path.join(PROJECT_ROOT, "Dataset", "dataset_general_corpus.csv")

# 1. Import Lexicon Classifier
try:
    from lexicon_classifier import score_comment_lexicon
except ImportError:
    sys.path.append(BASE_DIR)
    from lexicon_classifier import score_comment_lexicon

# 2. Import Naive Bayes Classifier
sys.path.append(NAIVE_BAYES_DIR)
try:
    import naive_bayes_classifier as nbc
except ImportError:
    nbc = None

# 3. Import SVM Classifier
sys.path.append(SVM_DIR)
try:
    import svm_classifier as svmc
except ImportError:
    svmc = None

# 4. Import IndoBERT Classifier
sys.path.append(INDOBERT_DIR)
try:
    import indobert_classifier as ibc
except ImportError:
    ibc = None


def run_benchmark():
    print("\n" + "=" * 105)
    print("   BENCHMARK KOMPARASI 4 MODEL: CUSTOM LEXICON vs NAIVE BAYES vs SVM vs IndoBERT (Fine-Tuned)")
    print("=" * 105)
    print(f"[+] Dataset target : {DATASET_PATH}")

    if not os.path.exists(DATASET_PATH):
        print(f"[!] Error: File dataset {DATASET_PATH} tidak ditemukan!")
        return

    df = pd.read_csv(DATASET_PATH)
    df_test = df.copy()
    y_test = df_test["kategori_komentar"].str.lower().str.strip().tolist()
    test_size = len(df_test)
    print(f"[✓] Berhasil memuat Gold Standard Test Set: {test_size:,} baris.\n")

    # ========================================================
    # 1. EVALUASI CUSTOM LEXICON
    # ========================================================
    print("-" * 105)
    print("[1/4] Menguji Model 1: Custom Rule-Based Lexicon...")
    t0 = time.time()
    lex_preds, lex_confs = [], []

    for text in df_test["komentar_raw"]:
        res = score_comment_lexicon(text)
        lex_preds.append(res["category"])
        lex_confs.append(res["confidence"])

    lex_duration = time.time() - t0
    lex_speed = (lex_duration / test_size) * 1000

    lex_acc = accuracy_score(y_test, lex_preds)
    lex_macro_f1 = f1_score(y_test, lex_preds, average="macro")
    lex_weighted_f1 = f1_score(y_test, lex_preds, average="weighted")
    lex_kappa = cohen_kappa_score(y_test, lex_preds)
    print(f"[✓] Selesai dalam {lex_duration:.2f} detik ({lex_speed:.2f} ms/sampel).")
    print(f"    - Akurasi  : {lex_acc * 100:.2f}% | Macro F1: {lex_macro_f1 * 100:.2f}% | Kappa: {lex_kappa:.4f}")

    # ========================================================
    # 2. EVALUASI NAIVE BAYES
    # ========================================================
    print("-" * 105)
    print("[2/4] Menguji Model 2: Complement Naive Bayes (Probabilistic + Signal Features)...")
    nb_preds, nb_confs = [], []
    nb_duration, nb_speed = 0.0, 0.0

    if nbc is not None:
        nb_model_path = os.path.join(NAIVE_BAYES_DIR, "model_naive_bayes.joblib")
        t0 = time.time()
        for text in df_test["komentar_raw"]:
            res = nbc.predict_sentiment(text, model_path=nb_model_path)
            nb_preds.append(res["category"])
            nb_confs.append(res["confidence"])
        nb_duration = time.time() - t0
        nb_speed = (nb_duration / test_size) * 1000

        nb_acc = accuracy_score(y_test, nb_preds)
        nb_macro_f1 = f1_score(y_test, nb_preds, average="macro")
        nb_weighted_f1 = f1_score(y_test, nb_preds, average="weighted")
        nb_kappa = cohen_kappa_score(y_test, nb_preds)
        print(f"[✓] Selesai dalam {nb_duration:.2f} detik ({nb_speed:.2f} ms/sampel).")
        print(f"    - Akurasi  : {nb_acc * 100:.2f}% | Macro F1: {nb_macro_f1 * 100:.2f}% | Kappa: {nb_kappa:.4f}")
    else:
        print("[!] Modul naive_bayes_classifier tidak dapat dimuat.")
        nb_acc, nb_macro_f1, nb_weighted_f1, nb_kappa = 0, 0, 0, 0

    # ========================================================
    # 3. EVALUASI SUPPORT VECTOR MACHINE (SVM)
    # ========================================================
    print("-" * 105)
    print("[3/4] Menguji Model 3: Support Vector Machine (LinearSVC Calibrated)...")
    svm_preds, svm_confs = [], []
    svm_duration, svm_speed = 0.0, 0.0

    if svmc is not None:
        svm_model_path = os.path.join(SVM_DIR, "model_svm.joblib")
        t0 = time.time()
        for text in df_test["komentar_raw"]:
            res = svmc.predict_sentiment_svm(text, model_path=svm_model_path)
            svm_preds.append(res["category"])
            svm_confs.append(res["confidence"])
        svm_duration = time.time() - t0
        svm_speed = (svm_duration / test_size) * 1000

        svm_acc = accuracy_score(y_test, svm_preds)
        svm_macro_f1 = f1_score(y_test, svm_preds, average="macro")
        svm_weighted_f1 = f1_score(y_test, svm_preds, average="weighted")
        svm_kappa = cohen_kappa_score(y_test, svm_preds)
        print(f"[✓] Selesai dalam {svm_duration:.2f} detik ({svm_speed:.2f} ms/sampel).")
        print(f"    - Akurasi  : {svm_acc * 100:.2f}% | Macro F1: {svm_macro_f1 * 100:.2f}% | Kappa: {svm_kappa:.4f}")
    else:
        print("[!] Modul svm_classifier tidak dapat dimuat.")
        svm_acc, svm_macro_f1, svm_weighted_f1, svm_kappa = 0, 0, 0, 0

    # ========================================================
    # 4. EVALUASI IndoBERT (FINE-TUNED)
    # ========================================================
    print("-" * 105)
    print("[4/4] Menguji Model 4: IndoBERT (indobenchmark/indobert-base-p1 Fine-Tuned)...")
    bert_preds, bert_confs = [], []
    bert_duration, bert_speed = 0.0, 0.0

    if ibc is not None:
        indobert_model_dir = os.path.join(INDOBERT_DIR, "indobert_general_final")
        if not os.path.exists(indobert_model_dir):
            indobert_model_dir = os.path.join(INDOBERT_DIR, "indoBERT_general")
        t0 = time.time()

        # Gunakan batch prediction untuk efisiensi (GPU batching)
        raw_texts = df_test["komentar_raw"].tolist()
        batch_results = ibc.predict_batch_indobert(raw_texts, model_dir=indobert_model_dir, batch_size=32)

        for res in batch_results:
            bert_preds.append(res["category"])
            bert_confs.append(res["confidence"])

        bert_duration = time.time() - t0
        bert_speed = (bert_duration / test_size) * 1000

        bert_acc = accuracy_score(y_test, bert_preds)
        bert_macro_f1 = f1_score(y_test, bert_preds, average="macro")
        bert_weighted_f1 = f1_score(y_test, bert_preds, average="weighted")
        bert_kappa = cohen_kappa_score(y_test, bert_preds)
        print(f"[✓] Selesai dalam {bert_duration:.2f} detik ({bert_speed:.2f} ms/sampel).")
        print(f"    - Akurasi  : {bert_acc * 100:.2f}% | Macro F1: {bert_macro_f1 * 100:.2f}% | Kappa: {bert_kappa:.4f}")
    else:
        print("[!] Modul indobert_classifier tidak dapat dimuat.")
        print("    Pastikan torch dan transformers sudah terinstall: pip install torch transformers")
        bert_acc, bert_macro_f1, bert_weighted_f1, bert_kappa = 0, 0, 0, 0

    # ========================================================
    # 5. TABEL KOMPARASI UTAMA (4 MODEL)
    # ========================================================
    categories = ["complaint", "praise", "question", "suggestion"]

    print("\n" + "=" * 105)
    print("                          TABEL KOMPARASI PERFORMA 4 MODEL NLP")
    print("=" * 105)
    print(f"{'Metrik Evaluasi':<23} | {'1. Lexicon':<14} | {'2. Naive Bayes':<14} | {'3. SVM':<14} | {'4. IndoBERT':<14}")
    print("-" * 105)
    print(f"{'Akurasi (Accuracy)':<23} | {lex_acc*100:6.2f}%{' ':6} | {nb_acc*100:6.2f}%{' ':6} | {svm_acc*100:6.2f}%{' ':6} | {bert_acc*100:6.2f}%")
    print(f"{'Macro F1-Score':<23} | {lex_macro_f1*100:6.2f}%{' ':6} | {nb_macro_f1*100:6.2f}%{' ':6} | {svm_macro_f1*100:6.2f}%{' ':6} | {bert_macro_f1*100:6.2f}%")
    print(f"{'Weighted F1-Score':<23} | {lex_weighted_f1*100:6.2f}%{' ':6} | {nb_weighted_f1*100:6.2f}%{' ':6} | {svm_weighted_f1*100:6.2f}%{' ':6} | {bert_weighted_f1*100:6.2f}%")
    print(f"{'Cohen Kappa':<23} | {lex_kappa:7.4f}{' ':6} | {nb_kappa:7.4f}{' ':6} | {svm_kappa:7.4f}{' ':6} | {bert_kappa:7.4f}")

    # Rata-rata keyakinan (hanya jika ada prediksi)
    avg_lex = np.mean(lex_confs)*100 if lex_confs else 0
    avg_nb = np.mean(nb_confs)*100 if nb_confs else 0
    avg_svm = np.mean(svm_confs)*100 if svm_confs else 0
    avg_bert = np.mean(bert_confs)*100 if bert_confs else 0
    print(f"{'Rata-rata Keyakinan':<23} | {avg_lex:6.2f}%{' ':6} | {avg_nb:6.2f}%{' ':6} | {avg_svm:6.2f}%{' ':6} | {avg_bert:6.2f}%")
    print(f"{'Kecepatan Inferensi':<23} | {lex_speed:6.2f} ms{' ':5} | {nb_speed:6.2f} ms{' ':5} | {svm_speed:6.2f} ms{' ':5} | {bert_speed:6.2f} ms")
    print("=" * 105)

    # Breakdown Per-Class F1
    print("\n" + "-" * 105)
    print("RINCIAN F1-SCORE PER KATEGORI INTENT:")
    print("-" * 105)
    print(f"{'Kategori Target':<23} | {'F1 Lexicon':<14} | {'F1 Naive Bayes':<14} | {'F1 SVM':<14} | {'F1 IndoBERT':<14}")
    print("-" * 105)

    lex_rep = classification_report(y_test, lex_preds, output_dict=True, zero_division=0)
    nb_rep = classification_report(y_test, nb_preds, output_dict=True, zero_division=0) if nb_preds else {}
    svm_rep = classification_report(y_test, svm_preds, output_dict=True, zero_division=0) if svm_preds else {}
    bert_rep = classification_report(y_test, bert_preds, output_dict=True, zero_division=0) if bert_preds else {}

    for cat in categories:
        f1_lex = lex_rep.get(cat, {}).get("f1-score", 0.0) * 100
        f1_nb = nb_rep.get(cat, {}).get("f1-score", 0.0) * 100
        f1_svm = svm_rep.get(cat, {}).get("f1-score", 0.0) * 100
        f1_bert = bert_rep.get(cat, {}).get("f1-score", 0.0) * 100

        # Tandai model terbaik untuk kategori ini
        scores = {"Lex": f1_lex, "NB": f1_nb, "SVM": f1_svm, "BERT": f1_bert}
        best_model = max(scores, key=scores.get)
        tag = f" ({best_model} ⭐)"
        print(f"{cat:<23} | {f1_lex:6.2f}%{' ':6} | {f1_nb:6.2f}%{' ':6} | {f1_svm:6.2f}%{' ':6} | {f1_bert:6.2f}%{tag}")
    print("-" * 105)

    # Classification Report detail per model
    print("\n" + "=" * 105)
    print("CLASSIFICATION REPORT DETAIL — IndoBERT (Fine-Tuned)")
    print("=" * 105)
    if bert_preds:
        print(classification_report(y_test, bert_preds, target_names=categories, digits=4))

    # ========================================================
    # 6. KESIMPULAN
    # ========================================================
    all_accs = {"Custom Lexicon": lex_acc, "Naive Bayes": nb_acc, "SVM (LinearSVC)": svm_acc, "IndoBERT": bert_acc}
    all_f1s = {"Custom Lexicon": lex_macro_f1, "Naive Bayes": nb_macro_f1, "SVM (LinearSVC)": svm_macro_f1, "IndoBERT": bert_macro_f1}

    best_acc_model = max(all_accs, key=all_accs.get)
    best_f1_model = max(all_f1s, key=all_f1s.get)

    print("\n" + "=" * 105)
    print("                          KESIMPULAN AKADEMIK SKRIPSI")
    print("=" * 105)
    print(f"[🏆] Model Akurasi Tertinggi : {best_acc_model} ({all_accs[best_acc_model]*100:.2f}%)")
    print(f"[🏆] Model Macro F1 Terbaik  : {best_f1_model} ({all_f1s[best_f1_model]*100:.2f}%)")
    print()
    print("  Peringkat Performa (berdasarkan Macro F1):")
    ranked = sorted(all_f1s.items(), key=lambda x: -x[1])
    for rank, (name, score) in enumerate(ranked, 1):
        acc_score = all_accs[name]
        print(f"    {rank}. {name:<20} — Macro F1: {score*100:.2f}% | Akurasi: {acc_score*100:.2f}%")
    print("=" * 105 + "\n")


if __name__ == "__main__":
    run_benchmark()
