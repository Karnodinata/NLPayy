"""
IndoBERT Classifier — Klasifikasi Intensi Komentar YouTube Berbahasa Indonesia.
Menggunakan model IndoBERT (indobenchmark/indobert-base-p1) yang sudah di-fine-tune
pada korpus komentar media sosial Indonesia multi-domain & kebijakan/politik.

Kategori Klasifikasi (4 Kelas):
    1. complaint  : Keluhan, kritik, protes, sarkasme
    2. praise     : Pujian, apresiasi, dukungan publik
    3. question   : Pertanyaan informasi, jadwal, prosedur, teknis
    4. suggestion : Saran, usulan perbaikan, rekomendasi kebijakan
"""

import os
import sys
import re
import argparse
import json
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(_CURRENT_DIR, "indobert_general_final")
if not os.path.exists(MODEL_DIR):
    MODEL_DIR = os.path.join(_CURRENT_DIR, "indoBERT_general")
METADATA_PATH = os.path.join(MODEL_DIR, "training_metadata.json")

# Label mapping (harus konsisten dengan training notebook)
LABEL2ID = {"complaint": 0, "praise": 1, "question": 2, "suggestion": 3}
ID2LABEL = {v: k for k, v in LABEL2ID.items()}

LABEL_NAMES_ID = {
    "complaint": "Complaint (Keluhan / Kritik / Protes)",
    "praise": "Praise (Pujian / Apresiasi / Dukungan)",
    "suggestion": "Suggestion (Saran / Masukan / Usulan)",
    "question": "Question (Pertanyaan / Permintaan Informasi)",
}


# ============================================================
# TEXT PREPROCESSING (konsisten dengan training notebook)
# ============================================================
def preprocess_for_bert(text):
    """Preprocessing minimal — biarkan IndoBERT tokenizer menangani sisanya."""
    if not isinstance(text, str):
        return ""
    text = re.sub(r"@[A-Za-z0-9_.-]+", "", text)   # Hapus mention
    text = re.sub(r"https?://\S+", "", text)         # Hapus URL
    text = re.sub(r"#\w+", "", text)                 # Hapus hashtag
    text = re.sub(r"\s+", " ", text).strip()          # Normalisasi spasi
    return text


# ============================================================
# LAZY MODEL LOADING (Singleton Pattern)
# ============================================================
_GLOBAL_MODEL = None
_GLOBAL_TOKENIZER = None
_GLOBAL_DEVICE = None


def load_model(model_dir=MODEL_DIR):
    """
    Muat model IndoBERT fine-tuned secara lazy (hanya sekali).
    Otomatis pilih GPU jika tersedia, fallback ke CPU.
    """
    global _GLOBAL_MODEL, _GLOBAL_TOKENIZER, _GLOBAL_DEVICE

    if _GLOBAL_MODEL is not None:
        return _GLOBAL_MODEL, _GLOBAL_TOKENIZER, _GLOBAL_DEVICE

    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as e:
        raise ImportError(
            f"[!] Dependensi belum terinstall: {e}\n"
            "    Jalankan: pip install torch transformers"
        )

    if not os.path.exists(model_dir):
        raise FileNotFoundError(
            f"[!] Folder model IndoBERT tidak ditemukan: {model_dir}\n"
            "    Pastikan model sudah diekstrak dari hasil training Colab."
        )

    # Pilih device: GPU jika tersedia, CPU sebagai fallback
    _GLOBAL_DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print(f"[+] Memuat model IndoBERT dari: {model_dir} ...")
    _GLOBAL_TOKENIZER = AutoTokenizer.from_pretrained(model_dir)
    _GLOBAL_MODEL = AutoModelForSequenceClassification.from_pretrained(model_dir)
    _GLOBAL_MODEL.to(_GLOBAL_DEVICE)
    _GLOBAL_MODEL.eval()  # Mode evaluasi (nonaktifkan dropout)

    device_name = "CPU"
    if _GLOBAL_DEVICE.type == "cuda":
        device_name = torch.cuda.get_device_name(0)
    print(f"[✓] Model IndoBERT dimuat pada device: {device_name}")

    return _GLOBAL_MODEL, _GLOBAL_TOKENIZER, _GLOBAL_DEVICE


# ============================================================
# PREDICTION / INFERENSI
# ============================================================
def predict_sentiment_indobert(comment_text, model_dir=MODEL_DIR):
    """
    Prediksi kategori intent satu komentar menggunakan IndoBERT fine-tuned.

    Args:
        comment_text (str): Teks komentar mentah dari media sosial.
        model_dir (str): Path ke folder model IndoBERT fine-tuned.

    Returns:
        dict: {
            raw_text, clean_text, category, category_label,
            confidence, probabilities
        }
    """
    import torch

    model, tokenizer, device = load_model(model_dir)

    # Preprocessing
    clean = preprocess_for_bert(comment_text)
    if not clean or len(clean) < 2:
        return {
            "raw_text": comment_text,
            "clean_text": "",
            "category": "praise",
            "category_label": LABEL_NAMES_ID["praise"],
            "confidence": 0.50,
            "probabilities": {k: 0.25 for k in LABEL2ID.keys()},
        }

    # Tokenisasi
    encoding = tokenizer(
        clean,
        truncation=True,
        padding="max_length",
        max_length=128,
        return_tensors="pt"
    )
    input_ids = encoding["input_ids"].to(device)
    attention_mask = encoding["attention_mask"].to(device)

    # Inferensi tanpa gradient (hemat memori)
    with torch.no_grad():
        outputs = model(input_ids=input_ids, attention_mask=attention_mask)
        logits = outputs.logits

    # Konversi logits ke probabilitas via softmax
    probs = torch.nn.functional.softmax(logits, dim=-1).cpu().numpy()[0]

    # Ambil prediksi terbaik
    best_idx = int(np.argmax(probs))
    category = ID2LABEL[best_idx]
    confidence = float(probs[best_idx])

    prob_dict = {ID2LABEL[i]: float(round(p, 4)) for i, p in enumerate(probs)}

    return {
        "raw_text": comment_text,
        "clean_text": clean,
        "category": category,
        "category_label": LABEL_NAMES_ID.get(category, category),
        "confidence": confidence,
        "probabilities": prob_dict,
    }


def predict_batch_indobert(texts, model_dir=MODEL_DIR, batch_size=32):
    """
    Prediksi batch komentar untuk benchmark/evaluasi massal.
    Lebih efisien daripada loop predict_sentiment_indobert() satu-satu.

    Args:
        texts (list[str]): Daftar teks komentar mentah.
        model_dir (str): Path ke folder model.
        batch_size (int): Ukuran batch per forward pass.

    Returns:
        list[dict]: Daftar hasil prediksi.
    """
    import torch

    model, tokenizer, device = load_model(model_dir)
    results = []

    # Preprocess semua teks
    cleaned = [preprocess_for_bert(t) for t in texts]

    for i in range(0, len(cleaned), batch_size):
        batch_clean = cleaned[i:i + batch_size]
        batch_raw = texts[i:i + batch_size]

        # Tokenisasi batch
        encoding = tokenizer(
            batch_clean,
            truncation=True,
            padding="max_length",
            max_length=128,
            return_tensors="pt"
        )
        input_ids = encoding["input_ids"].to(device)
        attention_mask = encoding["attention_mask"].to(device)

        with torch.no_grad():
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            logits = outputs.logits

        probs = torch.nn.functional.softmax(logits, dim=-1).cpu().numpy()

        for j in range(len(batch_clean)):
            best_idx = int(np.argmax(probs[j]))
            category = ID2LABEL[best_idx]
            confidence = float(probs[j][best_idx])
            prob_dict = {ID2LABEL[k]: float(round(p, 4)) for k, p in enumerate(probs[j])}

            results.append({
                "raw_text": batch_raw[j],
                "clean_text": batch_clean[j],
                "category": category,
                "category_label": LABEL_NAMES_ID.get(category, category),
                "confidence": confidence,
                "probabilities": prob_dict,
            })

    return results


# ============================================================
# CLI INTERFACE
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IndoBERT Intent Classifier — NLPayy")
    parser.add_argument("--test", type=str, default=None, help="Uji klasifikasi satu kalimat")
    parser.add_argument("--info", action="store_true", help="Tampilkan metadata model")
    args = parser.parse_args()

    if args.info:
        if os.path.exists(METADATA_PATH):
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                meta = json.load(f)
            print("\n" + "=" * 60)
            print("         METADATA MODEL IndoBERT (Fine-Tuned NLPayy)")
            print("=" * 60)
            for k, v in meta.items():
                print(f"  {k:<20}: {v}")
            print("=" * 60)
        else:
            print("[!] File metadata tidak ditemukan.")
    elif args.test:
        res = predict_sentiment_indobert(args.test)
        print(f"\nKomentar  : {res['raw_text']}")
        print(f"Kategori  : {res['category'].upper()} ({res['confidence']*100:.1f}%)")
        print(f"Deskripsi : {res['category_label']}")
        print("Distribusi Probabilitas:")
        for cat, p in sorted(res["probabilities"].items(), key=lambda x: -x[1]):
            bar = "█" * int(p * 30)
            print(f"  {cat:<12}: {p*100:5.1f}%  {bar}")
    else:
        print("Gunakan --test \"kalimat\" untuk menguji, atau --info untuk metadata model.")
        print("Contoh: python indobert_classifier.py --test \"kereta bersih banget dan tepat waktu\"")

