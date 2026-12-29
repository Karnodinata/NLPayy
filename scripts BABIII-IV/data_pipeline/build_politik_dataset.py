import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.model_service import get_indobert_classifier, INDOBERT_MODEL_DIR

raw_file = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_politik_kebijakan_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_politik_kebijakan_clean.csv"

print("=" * 60)
print("MEMBANGUN DATASET POLITIK & KEBIJAKAN (NLPayy)")
print("=" * 60)

df = pd.read_csv(raw_file)
print(f"Data mentah terbaca: {len(df)} baris.")

# 1. Cleansing & Preprocessing Text
def clean_text_id(text):
    if not isinstance(text, str):
        return ""
    t = text.strip()
    # Hapus URL
    t = re.sub(r"https?://\S+|www\.\S+", "", t)
    # Hapus mention @username
    t = re.sub(r"@[\w\.-]+", "", t)
    # Hapus karakter non-ASCII (emoji)
    t = re.sub(r"[^\x00-\x7F]+", " ", t)
    # Hapus simbol aneh, sisakan huruf, angka, tanda baca dasar (? ! .)
    t = re.sub(r"[^\w\s\?\!\.,]", " ", t)
    # Normalisasi spasi
    t = re.sub(r"\s+", " ", t).strip()
    return t

df["komentar_bersih"] = df["raw_text"].apply(clean_text_id)

# Filter out empty or too short (< 3 chars)
df = df[df["komentar_bersih"].str.len() >= 4].copy()
print(f"Setelah pembersihan & filter teks pendek: {len(df)} baris valid.")

# 2. Rule-Based Heuristic Feature Detectors for Policy/Politics
QUESTION_PATTERN = re.compile(r"(\?|\b(apakah|kenapa|mengapa|kapan|gimana|bagaimana|adakah|siapa|kemana|apatah|knp|bgmn)\b)", re.IGNORECASE)
SUGGESTION_PATTERN = re.compile(r"\b(semoga|sebaiknya|seharusnya|mohon|tolong|saran|usul|harus|perlu|mending|hendaknya|jangan sampai|ke depan|kedepannya|harapan)\b", re.IGNORECASE)
COMPLAINT_PATTERN = re.compile(r"\b(parah|kecewa|blunder|bobrok|hancur|kacau|korupsi|bohong|gagal|buruk|rugi|sulit|susah|zalim|rusak|miskin|bodoh|tolol|ngaco|lemah|menyesal|kemunduran|ancaman|palsu|beban)\b", re.IGNORECASE)
PRAISE_PATTERN = re.compile(r"\b(mantap|keren|terbaik|hebat|bagus|sukses|salut|bangga|sehat selalu|alhamdulillah|luar biasa|panutan|berkualitas|berani|tegas|bijak|top|lanjutkan|setuju|berkah)\b", re.IGNORECASE)

# 3. Hybrid Labeling Engine (IndoBERT Transformer SOTA + Rule Priority)
print("\n[+] Menjalankan IndoBERT batch prediction untuk klasifikasi semantik...")
ibc = get_indobert_classifier()
bert_preds = []
if ibc:
    texts_to_predict = df["komentar_bersih"].tolist()
    # Batch predict dengan batch size 32
    bert_results = ibc.predict_batch_indobert(texts_to_predict, model_dir=str(INDOBERT_MODEL_DIR), batch_size=32)
    bert_preds = bert_results
else:
    print("[!] IndoBERT tidak tersedia, menggunakan fallback heuristic.")

final_labels = []
confidences = []

for idx, (_, row) in enumerate(df.iterrows()):
    txt_clean = row["komentar_bersih"]
    txt_raw = str(row["raw_text"])

    bert_cat = bert_preds[idx]["category"] if idx < len(bert_preds) else "praise"
    bert_conf = bert_preds[idx]["confidence"] if idx < len(bert_preds) else 0.75

    # Prioritas Rule Refinement untuk konteks Politik & Kebijakan
    is_q = bool(QUESTION_PATTERN.search(txt_clean) or "?" in txt_raw)
    is_sugg = bool(SUGGESTION_PATTERN.search(txt_clean))
    is_comp = bool(COMPLAINT_PATTERN.search(txt_clean))
    is_praise = bool(PRAISE_PATTERN.search(txt_clean))

    if is_q and not is_praise:
        label = "question"
        conf = max(bert_conf, 0.90)
    elif is_sugg and not is_comp:
        label = "suggestion"
        conf = max(bert_conf, 0.88)
    elif is_comp and not is_praise:
        label = "complaint"
        conf = max(bert_conf, 0.92)
    elif is_praise and not is_comp:
        label = "praise"
        conf = max(bert_conf, 0.92)
    else:
        # Gunakan prediksi IndoBERT yang sudah memahami semantik kontekstual
        label = bert_cat
        conf = bert_conf

    final_labels.append(label)
    confidences.append(round(conf, 4))

df["kategori_komentar"] = final_labels
df["confidence"] = confidences

# Simpan dataset lengkap
df_labeled_out = df[[
    "video_id", "video_url", "comment_id", "username", "likes", 
    "timestamp", "raw_text", "komentar_bersih", "kategori_komentar", "confidence", "topic"
]].rename(columns={"raw_text": "komentar_raw"})

df_labeled_out.to_csv(output_labeled, index=False, encoding="utf-8")

# Simpan dataset standar training (nlp_clean)
df_clean_out = df_labeled_out[["komentar_raw", "komentar_bersih", "kategori_komentar"]]
df_clean_out.to_csv(output_clean, index=False, encoding="utf-8")

print("\n" + "=" * 60)
print(f"SELESAI! DATASET POLITIK & KEBIJAKAN BERHASIL DIBUAT")
print("=" * 60)
print(f"Total baris valid: {len(df_clean_out)}")
print("\nDistribusi Intent:")
print(df_clean_out["kategori_komentar"].value_counts())
print("\nPersentase Intent:")
print((df_clean_out["kategori_komentar"].value_counts(normalize=True) * 100).round(2))

print(f"\n[✓] Dataset Labeled tersimpan di: {output_labeled}")
print(f"[✓] Dataset Standar NLP tersimpan di: {output_clean}")

