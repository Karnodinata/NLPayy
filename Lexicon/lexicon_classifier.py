"""
Custom Lexicon-Based Sentiment & Intent Classifier for Indonesian Comments.
Approach:
1. Rule-augmented Lexicon Scoring with Valence Shifters (Negation, Boosters, Diminishers).
2. Clause-based Contrastive Weighting (splits on 'tapi', 'padahal', etc.).
3. Rhetorical Question Detection (differentiates attacks from information inquiries).
4. Semantic Incongruity / Sarcasm Polarity Inversion.
5. Probability Calibration & Multi-Class Distribution (Complaint, Praise, Question, Suggestion).

CLI Flags:
- (no flag)    : Interactive CLI mode
- --test "..." : Analyze single comment with full evidence breakdown
- --eval       : Run evaluation on gold_standard_testset.csv (2,000 rows) and report metrics
"""

import os
import sys
import re
import json
import argparse
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix, f1_score

sys.stdout.reconfigure(encoding="utf-8")

# Import kamus leksikon
try:
    from lexicon_dictionary import (
        SLANG_MAP, NEGATION_WORDS, BOOSTER_WORDS, DIMINISHER_WORDS,
        CONTRAST_CONJUNCTIONS, PRAISE_DICT, COMPLAINT_DICT,
        QUESTION_DICT, SUGGESTION_DICT, SARCASM_TRIGGER_WORDS, NEG_SITUATION_WORDS
    )
except ImportError:
    from Lexicon.lexicon_dictionary import (
        SLANG_MAP, NEGATION_WORDS, BOOSTER_WORDS, DIMINISHER_WORDS,
        CONTRAST_CONJUNCTIONS, PRAISE_DICT, COMPLAINT_DICT,
        QUESTION_DICT, SUGGESTION_DICT, SARCASM_TRIGGER_WORDS, NEG_SITUATION_WORDS
    )

DATASET_CANDIDATE_PATHS = [
    os.path.join(os.path.dirname(__file__), "..", "Dataset", "gold_standard_testset.csv"),
    os.path.join("Dataset", "gold_standard_testset.csv"),
    os.path.join("..", "Dataset", "gold_standard_testset.csv"),
    "gold_standard_testset.csv",
    os.path.join(os.path.dirname(__file__), "..", "Dataset", "dataset_general_corpus.csv"),
]

LABEL_NAMES_ID = {
    "complaint": "Complaint (Keluhan / Kritik / Protes / Sarkasme)",
    "praise": "Praise (Pujian / Apresiasi / Dukungan)",
    "suggestion": "Suggestion (Saran / Masukan / Usulan)",
    "question": "Question (Pertanyaan / Permintaan Informasi)",
}

RHETORICAL_ATTACK_TRIGGERS = [
    r"\b(otak|akal)\s*(lu|lo|kamu|kau|nya)?\s*(kemana|dimana|kmn|dmn|sehat|dipake|ada gak)\b",
    r"\b(gak punya|tidak punya)\s*(otak|akal|malu|hati|pemda|gubernur|presiden|tanggung jawab)\b",
    r"\b(buzzer|cebong|kadrun|bot|penjilat)\s*(ya|kah|kan|lu|kamu|lo)\b",
    r"\b(bisa mikir|waras|sehat)\s*(gak|tidak|kah)?\b",
    r"\b(kok\s+(bego|tolol|goblok|aneh|kocak|lucu|bangsat|bisa|malah|gini|gitu|begitu|begini))\b",
    r"\b(sampai kapan|mau sampai kapan|apa gunanya|buat apa|gimana mau maju|mana janji|gini amat|apa kabar)\b",
    r"\b(siapa yang tanggung jawab|apa tidak malu|terus nasib|kapan sembuhnya|kapan majunya|kapan beresnya)\b",
    r"\b(tolol|bego|goblok|idiot|anjing|babi|kontol|bangsat|tai|dungu)\b",
]


_DYNAMIC_LEXICON_PATH = os.path.join(os.path.dirname(__file__), "..", "Dataset", "lexicon_dictionary.json")
_DYNAMIC_SENTIMENT_WEIGHTS = {}


def reload_dynamic_lexicon():
    """Muat ulang slang_map dan sentiment_weights dari Dataset/lexicon_dictionary.json ke RAM."""
    global _DYNAMIC_SENTIMENT_WEIGHTS
    if not os.path.exists(_DYNAMIC_LEXICON_PATH):
        return
    try:
        with open(_DYNAMIC_LEXICON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in data.get("slang_map", {}).items():
            SLANG_MAP[str(k).lower().strip()] = str(v).lower().strip()
        _DYNAMIC_SENTIMENT_WEIGHTS = {
            str(k).lower().strip(): v
            for k, v in data.get("sentiment_weights", {}).items()
            if isinstance(v, dict)
        }
    except Exception:
        pass


reload_dynamic_lexicon()


# ============================================================
# PREPROCESSING
# ============================================================
def preprocess_text(raw_text):
    """Membersihkan teks dan normalisasi slang."""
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


def split_contrast_clauses(text):
    """
    Membagi teks berdasarkan kata hubung pertentangan (tapi, padahal, dll).
    Klausa setelah 'tapi' diberi bobot lebih tinggi (1.8x).
    """
    pattern = r"\b(" + "|".join(re.escape(w) for w in CONTRAST_CONJUNCTIONS) + r")\b"
    parts = re.split(pattern, text)
    if len(parts) <= 1:
        return [(text, 1.0)]

    clauses = []
    current_clause = parts[0]
    clauses.append((current_clause, 0.8))  # Klausa sebelum 'tapi'

    i = 1
    while i < len(parts):
        conj = parts[i]
        clause_body = parts[i + 1] if i + 1 < len(parts) else ""
        clauses.append((f"{conj} {clause_body}", 1.8))  # Klausa setelah 'tapi' mendapat bobot utama
        i += 2

    return clauses


# ============================================================
# LEXICON SCORING ENGINE
# ============================================================
def score_comment_lexicon(raw_text):
    """
    Menghitung skor sentimen & intent menggunakan pendekatan berbasis leksikon
    dengan context-aware valence shifting & sarcasm inversion.
    """
    clean = preprocess_text(raw_text)
    raw_lower = str(raw_text).lower()

    if not clean:
        return {
            "category": "praise",
            "category_label": LABEL_NAMES_ID["praise"],
            "confidence": 0.25,
            "probabilities": {"complaint": 0.25, "praise": 0.25, "question": 0.25, "suggestion": 0.25},
            "scores": {"complaint": 0.0, "praise": 0.0, "question": 0.0, "suggestion": 0.0},
            "evidence": [],
            "notes": ["Teks kosong/hanya simbol"]
        }

    evidence = []
    notes = []

    # Inisialisasi akumulator skor
    score_praise = 0.0
    score_complaint = 0.0
    score_question = 0.0
    score_suggestion = 0.0

    # 1. CEK DETEKSI SARKASME / INCONGRUITY
    has_sarcasm_trigger = any(w in clean for w in SARCASM_TRIGGER_WORDS) or any(w in raw_lower for w in SARCASM_TRIGGER_WORDS)
    has_neg_situation = any(w in clean for w in NEG_SITUATION_WORDS) or any(w in raw_lower for w in NEG_SITUATION_WORDS)
    is_sarcastic = has_sarcasm_trigger and has_neg_situation

    # 2. CEK PERTANYAAN RETORIS / HINAAN
    is_rhetorical_attack = any(re.search(p, clean) for p in RHETORICAL_ATTACK_TRIGGERS) or any(re.search(p, raw_lower) for p in RHETORICAL_ATTACK_TRIGGERS)

    # 3. PROSES SETIAP KLAUSA DENGAN BOBOT KONTRAS
    clauses = split_contrast_clauses(clean)
    for clause_text, clause_weight in clauses:
        words = re.findall(r"\b\w+\b|[.,?!]", clause_text)
        n = len(words)

        # Scanning N-gram (Bigram & Trigram matching first)
        matched_indices = set()

        # Check multi-word phrase matching
        for length in [3, 2, 1]:
            for i in range(n - length + 1):
                if any(idx in matched_indices for idx in range(i, i + length)):
                    continue
                phrase = " ".join(words[i:i + length])

                # Check preceding negation in a 3-token backward window
                negated = False
                for back in range(max(0, i - 3), i):
                    if words[back] in NEGATION_WORDS:
                        negated = True
                        break

                # Check preceding booster / diminisher
                multiplier = 1.0
                for back in range(max(0, i - 2), i):
                    if words[back] in BOOSTER_WORDS:
                        multiplier *= BOOSTER_WORDS[words[back]]
                        break
                    elif words[back] in DIMINISHER_WORDS:
                        multiplier *= DIMINISHER_WORDS[words[back]]
                        break

                # A. PRAISE MATCH
                if phrase in PRAISE_DICT:
                    base_val = PRAISE_DICT[phrase] * multiplier * clause_weight
                    if negated:
                        # "tidak bagus" -> menjadi keluhan
                        score_complaint += base_val * 1.2
                        evidence.append(f"negated_praise:'tidak {phrase}' (+{base_val:.2f} comp)")
                    else:
                        score_praise += base_val
                        evidence.append(f"praise:'{phrase}' (+{base_val:.2f})")
                    for idx in range(i, i + length):
                        matched_indices.add(idx)

                # B. COMPLAINT MATCH
                elif phrase in COMPLAINT_DICT:
                    base_val = COMPLAINT_DICT[phrase] * multiplier * clause_weight
                    if negated:
                        # "tidak rusak" -> menetralisir komplain
                        score_praise += base_val * 0.5
                        evidence.append(f"negated_complaint:'tidak {phrase}' (+{base_val*0.5:.2f} praise)")
                    else:
                        score_complaint += base_val
                        evidence.append(f"complaint:'{phrase}' (+{base_val:.2f})")
                    for idx in range(i, i + length):
                        matched_indices.add(idx)

                # C. QUESTION MATCH
                elif phrase in QUESTION_DICT:
                    base_val = QUESTION_DICT[phrase] * clause_weight
                    score_question += base_val
                    evidence.append(f"question:'{phrase}' (+{base_val:.2f})")
                    for idx in range(i, i + length):
                        matched_indices.add(idx)

                # D. SUGGESTION MATCH
                elif phrase in SUGGESTION_DICT:
                    base_val = SUGGESTION_DICT[phrase] * clause_weight
                    score_suggestion += base_val
                    evidence.append(f"suggestion:'{phrase}' (+{base_val:.2f})")
                    for idx in range(i, i + length):
                        matched_indices.add(idx)

    # 3b. DYNAMIC SENTIMENT WEIGHTS (Dataset/lexicon_dictionary.json)
    for kw, meta in _DYNAMIC_SENTIMENT_WEIGHTS.items():
        if not kw or not isinstance(meta, dict):
            continue
        if re.search(r"\b" + re.escape(kw) + r"\b", clean):
            w_val = float(meta.get("weight", 2.0))
            target_intent = str(meta.get("intent", "")).lower().strip()
            if target_intent == "praise":
                score_praise += w_val
                evidence.append(f"dyn_praise:'{kw}' (+{w_val:.1f})")
            elif target_intent == "complaint":
                score_complaint += w_val
                evidence.append(f"dyn_complaint:'{kw}' (+{w_val:.1f})")
            elif target_intent == "question":
                score_question += w_val
                evidence.append(f"dyn_question:'{kw}' (+{w_val:.1f})")
            elif target_intent == "suggestion":
                score_suggestion += w_val
                evidence.append(f"dyn_suggestion:'{kw}' (+{w_val:.1f})")

    # 4. FITUR TANDA BACA & STRUKTURAL
    has_qmark = "?" in raw_text or "?" in clean
    has_exclam = "!" in raw_text or "!" in clean

    # Disambiguasi: meminta saran / perbandingan pilihan -> QUESTION (bukan Suggestion)
    is_asking_advice = bool(
        re.search(r"\b(minta\s+saran|saran\s+dong|kasih\s+saran|rekomendasi\s+dong|minta\s+rekomendasi)\b", clean) or
        re.search(r"\b(mending|pilih|bagusan)\s+[\w\s]{2,25}\s+atau\s+[\w\s]{2,25}\b", clean) or
        re.search(r"\bworth\s+it\s+(tidak|mana|kah)\b", clean)
    )

    # Deteksi pola pertanyaan percakapan (tanpa tanda tanya)
    is_conversational_question = bool(
        is_asking_advice or
        re.search(r"\b(apakah|kapan|kemana|dimana|gimana|bagaimana|kenapa|mengapa|berapaan?)\b", clean) or
        re.search(r"\b(bisa|ada|boleh|berlaku|aman|cocok)\s+(tidak|kah)\b", clean) or
        re.search(r"\b(mau\s+tanya|mau\s+nanya|izin\s+bertanya|numpang\s+tanya|ada\s+yang\s+tau|beli\s+dimana|harganya\s+berapa|judulnya\s+apa|bedanya\s+apa)\b", clean) or
        re.search(r"\b(belum\s+bisa|belum\s+ada|belum\s+buka|belum\s+muncul)\s*(ya+|kah|min)?\b", clean)
    )

    if is_asking_advice:
        score_question += 3.0
        score_suggestion = max(0.0, score_suggestion - 2.0)
        evidence.append("asking_advice_pattern (+3.0 quest)")

    if has_qmark or is_conversational_question:
        if is_rhetorical_attack or (score_complaint >= 2.3 and not is_asking_advice):
            score_complaint += 2.2
            evidence.append("rhetorical_complaint_q (+2.2 comp)")
            notes.append("Pertanyaan retoris/keluhan dialihkan ke Complaint")
        else:
            q_bonus = 2.5 if has_qmark else 2.0
            score_question += q_bonus
            evidence.append(f"question_pattern (+{q_bonus:.1f} quest)")

    if has_exclam:
        # Tanda seru memperkuat sentimen dominan
        if score_complaint > score_praise:
            score_complaint *= 1.2
        elif score_praise > score_complaint:
            score_praise *= 1.2

    # Suffix matching untuk saran (-kanlah, -lah, sebaiknya)
    for w in re.findall(r"\b\w+lah\b|\b\w+kanlah\b", clean):
        if w not in ["adalah", "inilah", "itulah", "sudahlah", "masalah", "salah", "kalah", "padahal"]:
            score_suggestion += 1.5
            evidence.append(f"sugg_suffix:'{w}' (+1.5)")

    # 5. INVERSI SARKASME
    if is_sarcastic:
        score_complaint += score_praise * 1.5 + 4.0
        score_praise = 0.0
        notes.append("Sarkasme terdeteksi (pujian semu disandingkan dengan krisis/kesulitan hidup)")
        evidence.append("sarcasm_inversion (praise -> complaint)")

    # 6. HITUNG PROBABILITAS TERKALIBRASI (SOFTMAX)
    scores = {
        "complaint": max(0.0, score_complaint),
        "praise": max(0.0, score_praise),
        "question": max(0.0, score_question),
        "suggestion": max(0.0, score_suggestion)
    }

    total_score = sum(scores.values())
    if total_score == 0:
        if re.search(r"\b(tolong|coba|cobain|undang|bahas|ajak|ajakin|review|yuk|ayo|mari|semoga|harap|moga|next|harus|jangan)\b", clean):
            scores["suggestion"] = 1.0
            predicted_cat = "suggestion"
            confidence = 0.52
            probs = {"complaint": 0.16, "praise": 0.16, "question": 0.16, "suggestion": 0.52}
        elif re.search(r"\b(wah|waw|asik|seru|hore|yey|mantul|keren|mantap|bagus|sukses|sehat|terima\s+kasih|makasih|suka|lucu|ngakak|haha|wkwk|amin|aamiin|dukung|setuju|kangen|cinta)\b", clean):
            scores["praise"] = 1.0
            predicted_cat = "praise"
            confidence = 0.52
            probs = {"complaint": 0.16, "praise": 0.52, "question": 0.16, "suggestion": 0.16}
        elif re.search(r"(\?|\b(ya|kah|apa|mana|siapa|kapan|berapa|gimana|kenapa)\b$)", clean):
            scores["question"] = 1.0
            predicted_cat = "question"
            confidence = 0.50
            probs = {"complaint": 0.17, "praise": 0.16, "question": 0.50, "suggestion": 0.17}
        else:
            scores["complaint"] = 1.0
            probs = {"complaint": 0.46, "praise": 0.18, "question": 0.18, "suggestion": 0.18}
            predicted_cat = "complaint"
            confidence = 0.46
    else:
        # Temperature softmax untuk probabilitas yang tajam dan meyakinkan
        temp = 1.0
        raw_vals = np.array([scores["complaint"], scores["praise"], scores["question"], scores["suggestion"]])
        exp_vals = np.exp(raw_vals / temp)
        softmax_probs = exp_vals / np.sum(exp_vals)

        probs = {
            "complaint": round(float(softmax_probs[0]), 4),
            "praise": round(float(softmax_probs[1]), 4),
            "question": round(float(softmax_probs[2]), 4),
            "suggestion": round(float(softmax_probs[3]), 4)
        }

        predicted_cat = max(probs, key=probs.get)
        confidence = probs[predicted_cat]

    return {
        "raw_text": raw_text,
        "clean_text": clean,
        "category": predicted_cat,
        "category_label": LABEL_NAMES_ID[predicted_cat],
        "confidence": confidence,
        "probabilities": probs,
        "scores": {k: round(v, 2) for k, v in scores.items()},
        "is_sarcasm": bool(is_sarcastic),
        "evidence": evidence,
        "notes": notes
    }


# ============================================================
# EVALUASI DATASET
# ============================================================
def find_dataset_file():
    for p in DATASET_CANDIDATE_PATHS:
        if os.path.exists(p):
            return p
    return None


def evaluate_dataset(dataset_path=None):
    if dataset_path is None:
        dataset_path = find_dataset_file()

    if not dataset_path or not os.path.exists(dataset_path):
        print(f"[!] Error: File dataset {dataset_path} tidak ditemukan!")
        print("    Pastikan file gold_standard_testset.csv tersedia di folder Dataset/.")
        return None

    print("\n" + "=" * 70)
    print("      EVALUASI PERFORMA MODEL CUSTOM LEXICON (DATASET PENUH)")
    print("=" * 70)
    print(f"[+] Memuat dataset: {dataset_path} ...")
    df = pd.read_csv(dataset_path)
    print(f"[✓] Berhasil memuat {len(df):,} baris data.")

    y_true = df["kategori_komentar"].tolist()
    y_pred = []
    confidences = []

    print("[+] Menjalankan prediksi berbasis leksikon...")
    for idx, row in df.iterrows():
        res = score_comment_lexicon(row["komentar_raw"])
        y_pred.append(res["category"])
        confidences.append(res["confidence"])

    acc = accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(y_true, y_pred, average="macro")
    weighted_f1 = f1_score(y_true, y_pred, average="weighted")
    avg_conf = np.mean(confidences)

    print("\n" + "=" * 70)
    print("                 HASIL EVALUASI CUSTOM LEXICON")
    print("=" * 70)
    print(f"  Akurasi Keseluruhan : {acc * 100:.2f}%")
    print(f"  Macro F1-Score      : {macro_f1 * 100:.2f}%")
    print(f"  Weighted F1-Score   : {weighted_f1 * 100:.2f}%")
    print(f"  Rata-rata Keyakinan : {avg_conf * 100:.2f}%\n")

    report = classification_report(y_true, y_pred, digits=4)
    print(report)

    cm = confusion_matrix(y_true, y_pred, labels=["complaint", "praise", "question", "suggestion"])
    print("Confusion Matrix (complaint, praise, question, suggestion):")
    print(cm)
    print("=" * 70)

    return {
        "accuracy": acc,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "report": report,
        "confusion_matrix": cm
    }


# ============================================================
# INTERACTIVE CLI & SINGLE TEST
# ============================================================
def format_bar(prob, length=20):
    filled = int(round(prob * length))
    return "█" * filled + "░" * (length - filled)


def interactive_cli():
    print("\n" + "=" * 75)
    print("     ANALISIS SENTIMEN & INTENT (CUSTOM LEXICON-BASED)")
    print("=" * 75)
    print("[*] Model Lexicon siap.")
    print("Ketik komentar bebas untuk dianalisis. Ketik 'exit' untuk keluar.\n")

    while True:
        try:
            user_input = input(">> Komentar: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "keluar", "quit", "q"]:
                print("\n[+] Selesai.")
                break

            result = score_comment_lexicon(user_input)
            cat = result["category"].upper()
            label = result["category_label"]
            conf = result["confidence"] * 100

            print("\n" + "-" * 65)
            print(f"  Teks Mentah : \"{result['raw_text']}\"")
            print(f"  Teks Bersih : \"{result['clean_text']}\"")
            print(f"  Kategori    : [{cat}] {label}")
            print(f"  Keyakinan   : {conf:.1f}%")
            if result["notes"]:
                for n in result["notes"]:
                    print(f"  [!] Catatan : {n}")
            print()
            sorted_probs = sorted(result["probabilities"].items(), key=lambda x: x[1], reverse=True)
            for cls_name, prob_val in sorted_probs:
                pct = prob_val * 100
                bar = format_bar(prob_val)
                raw_s = result["scores"].get(cls_name, 0.0)
                marker = " ◄" if cls_name == result["category"] else ""
                print(f"    {cls_name:<11} : {pct:5.1f}%  [{bar}] (skor: {raw_s:4.1f}){marker}")

            if result["evidence"]:
                print(f"\n  Evidence Token: {', '.join(result['evidence'][:6])}")
            print("-" * 65 + "\n")

        except KeyboardInterrupt:
            print("\n[+] Program dihentikan.")
            break


def main():
    parser = argparse.ArgumentParser(description="Custom Lexicon Sentiment & Intent Classifier")
    parser.add_argument("--test", type=str, help="Uji satu kalimat komentar")
    parser.add_argument("--eval", action="store_true", help="Evaluasi model terhadap dataset")
    parser.add_argument("--data", type=str, default=None, help="Path ke file dataset CSV (default: gold_standard_testset.csv)")
    args = parser.parse_args()

    if args.eval:
        evaluate_dataset(args.data)
        return

    if args.test:
        res = score_comment_lexicon(args.test)
        print(f"Komentar  : {res['raw_text']}")
        print(f"Kategori  : {res['category'].upper()} ({res['confidence']*100:.1f}%)")
        print(f"Deskripsi : {res['category_label']}")
        if res["notes"]:
            print(f"Catatan   : {', '.join(res['notes'])}")
        print("Distribusi Probabilitas:")
        for k, v in res["probabilities"].items():
            print(f"  - {k:<11}: {v*100:.1f}% (skor: {res['scores'][k]})")
        if res["evidence"]:
            print(f"Evidence  : {', '.join(res['evidence'])}")
        return

    interactive_cli()


if __name__ == "__main__":
    main()
