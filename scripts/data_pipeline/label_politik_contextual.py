import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_politik_kebijakan_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_politik_kebijakan_clean.csv"

print("=" * 65)
print("MEMULAI ADVANCED CONTEXTUAL LABELING - DOMAIN POLITIK & KEBIJAKAN")
print(f"Sumber Input: {input_raw}")
print("=" * 65)

if not input_raw.exists():
    print(f"[ERR] File {input_raw} belum ditemukan!")
    sys.exit(1)

df = pd.read_csv(input_raw)
print(f"Data mentah terbaca: {len(df)} baris.", flush=True)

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
    # Sisakan huruf, angka, dan tanda baca dasar
    t = re.sub(r"[^\w\s\?\!\.,]", " ", t)
    # Normalisasi spasi berlebih
    t = re.sub(r"\s+", " ", t).strip()
    return t

df["komentar_bersih"] = df["raw_text"].apply(clean_text_id)

# Filter teks terlalu pendek (< 4 huruf) atau spam kosong
df = df[df["komentar_bersih"].str.len() >= 4].copy()
df.drop_duplicates(subset=["komentar_bersih"], inplace=True)
print(f"Setelah pembersihan & dedup: {len(df)} baris siap dilabeli.", flush=True)

# 2. Pola Sintaksis & Semantik Politik Indonesia (Political Lexicon & Nuances)

# A. SARKASME & SATIRE POLITIK KHAS NETIZEN (Langsung masuk COMPLAINT/KRITIK)
POLITICAL_SARCASM = re.compile(
    r"\b("
    r"wi wok de tok|we walk the talk|rakyat disuruh hemat|pejabat foya|dinasti makin|hebat dinastinya|"
    r"mantap dinastinya|selamat menikmati|nikmati pilihanmu|ngomong doang|omdo|pencitraan|"
    r"gimmick|cawe cawe|fufufafa|fufu fafa|terima kasih dinasti|luar biasa rezim|rezim terbaik|"
    r"makin jaya dinastinya|koruptor tersenyum|hukum tajam ke bawah|lucu negeri ini|konoha|"
    r"wakanda|negeri dongeng|dagelan|sandiwara|lelucon|boneka istana|penjilat|penjilat kekuasaan|"
    r"antek|buzzer|cebong|kadrun|partai cokelat|sok suci|sok pintar|rakyat miskin pejabat kaya|"
    r"rakyat sengsara|rakyat buntung|pajak dicekik|bisa bisanya|negara hukum katanya|paling bersih katanya"
    r")\b",
    re.IGNORECASE
)

# B. KRITIK & KELUHAN / KECAMAN (COMPLAINT)
COMPLAINT_PATTERN = re.compile(
    r"\b("
    r"korupsi|koruptor|suap|gratifikasi|nepotisme|oligarki|rezim|zalim|otoriter|bobrok|hancur|"
    r"rusak|kacau|parah|kecewa|mengecewakan|memalukan|menjijikkan|kejam|biadab|palsu|bohong|"
    r"menipu|manipulasi|rekayasa|kebohongan|pembodohan|dungu|bodoh|goblok|tolol|blunder|aib|"
    r"lemah|lambat|anggaran bocor|pajak naik|ppn naik|harga mahal|phk|pengangguran|kemiskinan|"
    r"tersiksa|menderita|sulit|susah|beban rakyat|merugikan|rugi|batal|rusuh|kriminal|mafia|"
    r"hukum tumpul|penindasan|dibungkam|intimidasi|disandera|dinasti|nepotisme|kolusi"
    r")\b",
    re.IGNORECASE
)

# C. SARAN & TUNTUTAN / REKOMENDASI (SUGGESTION)
SUGGESTION_PATTERN = re.compile(
    r"\b("
    r"sebaiknya|seharusnya|saran saya|usul saya|mohon|tolong|harus|perlu|mending|hendaknya|"
    r"jangan sampai|ke depan|kedepannya|kawal terus|usut tuntas|audit|tindak tegas|proses hukum|"
    r"bongkar|bubarkan|ganti menterinya|pecat|turunkan|evaluasi|evaluasi ulang|perbaiki|revisi|"
    r"perketat|benahi|dibersihkan|tegakkan hukum|jangan tebang pilih|perhatikan rakyat kecil|"
    r"fokus ekonomi|utamakan rakyat|tuntaskan|selesaikan|harapan saya|harapan kami"
    r")\b",
    re.IGNORECASE
)

# D. PERTANYAAN PUBLIK / INQUIRY (QUESTION)
QUESTION_PATTERN = re.compile(
    r"(\?|"
    r"\b(apakah|kenapa|mengapa|kapan|siapa|kemana|gimana|bagaimana|adakah|apatah|knp|bgmn|"
    r"beneran gak|bener gak sih|ada apa dengan|kok bisa|maksudnya apa|apa alasannya)\b"
    r")",
    re.IGNORECASE
)

# E. PUJIAN / APRESIASI / DUKUNGAN MURNI (PRAISE)
PRAISE_PATTERN = re.compile(
    r"\b("
    r"sehat selalu|sehat sllu|panjang umur|semoga sehat|barakallah|masya allah|alhamdulillah|"
    r"semoga berkah|salut|bangga|panutan|pemimpin hebat|pemimpin tegas|presiden terbaik|"
    r"sangat cerdas|cerdas|bijak|amanah|terima kasih|makasih mbak nana|makasih bang ferry|"
    r"makasih bung rocky|terbaik memang|keren banget|edukatif|sangat mendidik|bermanfaat|"
    r"membuka mata|luar biasa narasumbernya|mantap penjelasannya|analisis tajam|top markotop|"
    r"maju terus|sukses selalu|tetap semangat|lanjutkan perjuangan|berani membongkar|"
    r"solusi nyata|semoga terwujud|kami mendukung|setuju banget|sepakat|jempolan"
    r")\b",
    re.IGNORECASE
)

# 3. Klasifikasi Kontekstual Berbasis Aturan Hirarkis Berbobot
print("\n[+] Menjalankan contextual classification engine...", flush=True)

categories = []
confidences = []
evidence_tags = []

for idx, row in df.iterrows():
    raw = str(row["raw_text"])
    clean = str(row["komentar_bersih"]).lower()

    # Prioritas 1: SARKASME POLITIK -> COMPLAINT (Sering tertukar jadi praise pada model naif)
    sarcasm_match = POLITICAL_SARCASM.search(clean)
    if sarcasm_match:
        categories.append("complaint")
        confidences.append(0.96)
        evidence_tags.append(f"sarcasm:{sarcasm_match.group(0)}")
        continue

    # Prioritas 2: PERTANYAAN (QUESTION)
    # Catatan: Pertanyaan yang jelas-jelas mengkritik tetap masuk question jika strukturnya bertanya
    is_question = bool("?" in raw or QUESTION_PATTERN.search(clean))
    has_question_word = bool(re.search(r"\b(kenapa|mengapa|apakah|kapan|siapa|kemana|gimana|bagaimana)\b", clean))

    # Prioritas 3: SARAN / USULAN / TUNTUTAN HUKUM (SUGGESTION)
    sugg_match = SUGGESTION_PATTERN.search(clean)

    # Prioritas 4: KRITIK / KELUHAN EKSPLISIT (COMPLAINT)
    comp_match = COMPLAINT_PATTERN.search(clean)

    # Prioritas 5: PUJIAN / APRESIASI MURNI (PRAISE)
    praise_match = PRAISE_PATTERN.search(clean)

    # Resolusi Konflik:
    if is_question and (has_question_word or "?" in raw) and not praise_match:
        categories.append("question")
        confidences.append(0.94)
        evidence_tags.append("question_syntax")
    elif sugg_match and not comp_match:
        categories.append("suggestion")
        confidences.append(0.92)
        evidence_tags.append(f"sugg:{sugg_match.group(0)}")
    elif comp_match and not praise_match:
        categories.append("complaint")
        confidences.append(0.95)
        evidence_tags.append(f"criticism:{comp_match.group(0)}")
    elif praise_match and not comp_match:
        categories.append("praise")
        confidences.append(0.95)
        evidence_tags.append(f"praise:{praise_match.group(0)}")
    elif comp_match and praise_match:
        # Jika ada pujian dan celaan sekaligus di video politik, biasanya satire/perbandingan
        # Contoh: "presidennya hebat korupsinya makin mantap" -> COMPLAINT
        categories.append("complaint")
        confidences.append(0.89)
        evidence_tags.append(f"mixed_satire:{comp_match.group(0)}")
    elif is_question:
        categories.append("question")
        confidences.append(0.88)
        evidence_tags.append("question_mark")
    elif sugg_match:
        categories.append("suggestion")
        confidences.append(0.87)
        evidence_tags.append(f"sugg:{sugg_match.group(0)}")
    else:
        # Fallback teks opini netral / pernyataan pendek:
        # Evaluasi polaritas sentimen dasar
        if any(w in clean for w in ["rusak", "susah", "salah", "benci", "ancam", "ancaman", "gila", "aneh", "malu"]):
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment")
        elif any(w in clean for w in ["baik", "senang", "cinta", "semangat", "doa", "syukur", "hebat"]):
            categories.append("praise")
            confidences.append(0.80)
            evidence_tags.append("pos_sentiment")
        else:
            # Default mayoritas komentar politik yang bukan kritik atau pujian adalah ekspresi saran/diskusi
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("discourse")

df["kategori_komentar"] = categories
df["confidence"] = confidences
df["evidence"] = evidence_tags

# Simpan dataset lengkap
df_labeled_out = df[[
    "video_id", "video_url", "comment_id", "username", "likes", 
    "timestamp", "raw_text", "komentar_bersih", "kategori_komentar", "confidence", "evidence", "topic"
]].rename(columns={"raw_text": "komentar_raw"})

df_labeled_out.to_csv(output_labeled, index=False, encoding="utf-8")

# Simpan dataset standar training (nlp_clean)
df_clean_out = df_labeled_out[["komentar_raw", "komentar_bersih", "kategori_komentar"]]
df_clean_out.to_csv(output_clean, index=False, encoding="utf-8")

print("\n" + "=" * 65)
print(f"SELESAI! ADVANCED CONTEXTUAL DATASET POLITIK BERHASIL DIBUAT")
print("=" * 65)
print(f"Total baris valid: {len(df_clean_out)}")
print("\nDistribusi Intent Politik:")
print(df_clean_out["kategori_komentar"].value_counts())
print("\nPersentase Intent Politik:")
print((df_clean_out["kategori_komentar"].value_counts(normalize=True) * 100).round(2))

print(f"\n[✓] Dataset Labeled tersimpan di: {output_labeled}")
print(f"[✓] Dataset Standar NLP tersimpan di: {output_clean}")

