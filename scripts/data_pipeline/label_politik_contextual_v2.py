import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw   = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_politik_kebijakan_labeled.csv"
output_clean   = ROOT / "Dataset" / "dataset_politik_kebijakan_clean.csv"

print("=" * 65)
print("ADVANCED CONTEXTUAL LABELING v2 - DOMAIN POLITIK & KEBIJAKAN")
print(f"Input: {input_raw}")
print("=" * 65)

if not input_raw.exists():
    print(f"[ERR] File {input_raw} tidak ditemukan!")
    sys.exit(1)

df = pd.read_csv(input_raw)
print(f"Data mentah terbaca: {len(df)} baris.", flush=True)

# ===========================================================
# 1. PREPROCESSING
# ===========================================================
def clean_text_id(text):
    if not isinstance(text, str):
        return ""
    t = text.strip()
    t = re.sub(r"https?://\S+|www\.\S+", "", t)
    t = re.sub(r"@[\w\.-]+", "", t)
    t = re.sub(r"[^\x00-\x7F]+", " ", t)
    t = re.sub(r"[^\w\s\?\!\.,]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

df["komentar_bersih"] = df["raw_text"].apply(clean_text_id)
df = df[df["komentar_bersih"].str.len() >= 4].copy()
df.drop_duplicates(subset=["komentar_bersih"], inplace=True)
print(f"Setelah cleansing & dedup: {len(df)} baris.", flush=True)

# ===========================================================
# 2. PATTERN DEFINITIONS
# ===========================================================

# A. SARKASME POLITIK → langsung COMPLAINT
POLITICAL_SARCASM = re.compile(
    r"\b("
    r"wi wok de tok|we walk the talk|rakyat disuruh hemat|pejabat foya|dinasti makin|hebat dinastinya|"
    r"mantap dinastinya|selamat menikmati|nikmati pilihanmu|ngomong doang|omdo|pencitraan|"
    r"gimmick|cawe cawe|fufufafa|fufu fafa|terima kasih dinasti|luar biasa rezim|rezim terbaik|"
    r"makin jaya dinastinya|koruptor tersenyum|hukum tajam ke bawah|lucu negeri ini|konoha|"
    r"wakanda|negeri dongeng|dagelan|sandiwara|lelucon|boneka istana|penjilat|penjilat kekuasaan|"
    r"antek|buzzer|cebong|kadrun|partai cokelat|sok suci|sok pintar|rakyat miskin pejabat kaya|"
    r"rakyat sengsara|rakyat buntung|pajak dicekik|bisa bisanya|negara hukum katanya|paling bersih katanya|"
    r"presiden terbaik korupsinya|keren emang korupsinya|mantap korupsinya|luar biasa ngambil uangnya|"
    r"bagus banget padahal|hebat banget tapi|keren banget sayang|top banget tapi bohong"
    r")\b",
    re.IGNORECASE
)

# Sarkasme struktural: pujian DIIKUTI kontradiksi negatif dalam 1 kalimat
def is_structural_sarcasm(clean: str) -> bool:
    """Deteksi pola: [pujian] + [kata penghubung negatif] + [kata negatif]"""
    praise_words = r"(bagus|baik|hebat|keren|mantap|luar biasa|top|brilian|cerdas|bijak|pintar|pandai|terbaik)"
    negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|meskipun|walaupun|malah|malahan|justru)"
    neg_words = r"(korupsi|maling|bohong|nipu|manipulasi|bobrok|hancur|kacau|parah|gagal|abal|palsu|omong kosong|cuma janji|doang|ngopi|malas)"
    pattern = re.compile(
        praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
        re.IGNORECASE
    )
    return bool(pattern.search(clean))

# B. KRITIK/KELUHAN EKSPLISIT → COMPLAINT
COMPLAINT_PATTERN = re.compile(
    r"\b("
    r"korupsi|koruptor|suap|gratifikasi|nepotisme|oligarki|rezim|zalim|otoriter|bobrok|hancur|"
    r"rusak|kacau|parah|kecewa|mengecewakan|memalukan|menjijikkan|kejam|biadab|palsu|bohong|"
    r"menipu|manipulasi|rekayasa|kebohongan|pembodohan|dungu|bodoh|goblok|tolol|blunder|aib|"
    r"lemah|lambat|anggaran bocor|pajak naik|ppn naik|harga mahal|phk|pengangguran|kemiskinan|"
    r"tersiksa|menderita|sulit|susah|beban rakyat|merugikan|rugi|batal|rusuh|kriminal|mafia|"
    r"hukum tumpul|penindasan|dibungkam|intimidasi|disandera|dinasti|kolusi|gagal|tidak becus|"
    r"tidak mampu|tidak kompeten|salah langkah|kebijakan buruk|merugikan rakyat|tidak adil|"
    r"sewenang|sewenang wenang|kezaliman|diktator|otoriter|represi|sengsara|memprihatinkan|"
    r"tidak amanah|ingkar janji|janji palsu|janji tinggal janji|omong kosong|hasilnya nol"
    r")\b",
    re.IGNORECASE
)

# Sentimen negatif kuat → COMPLAINT (diperluas dari versi v1)
NEG_SENTIMENT_WORDS = [
    "rusak", "susah", "salah", "benci", "ancam", "ancaman", "gila", "aneh", "malu",
    "kesal", "marah", "jengkel", "sebal", "muak", "muntah", "jijik", "kecewa",
    "menyesal", "khawatir", "takut", "sedih", "berduka", "hancur", "chaos",
    "parah banget", "parahnya", "nggak bener", "ga bener", "tidak beres",
    "tidak benar", "tidak benar", "nggak becus", "ga becus", "ga bisa",
    "nggak bisa", "zonk", "ngawur", "asal", "sembarangan", "ceroboh", "bahaya"
]

# C. SARAN EKSPLISIT → SUGGESTION (hanya jika ada kata kunci eksplisit)
#    TIDAK lagi digunakan sebagai fallback; saran harus jelas tersurat
SUGGESTION_EXPLICIT = re.compile(
    r"\b("
    r"sebaiknya|seharusnya|harusnya|saran saya|saran kami|usul saya|usul kami|"
    r"mohon|tolong|minta|perlu|hendaknya|mending|mendingan|mending|lebih baik jika|"
    r"ke depan|kedepannya|harapan saya|harapan kami|semoga ke depan|"
    r"usut tuntas|audit|tindak tegas|proses hukum|bongkar|bubarkan|"
    r"ganti menterinya|ganti presidennya|pecat|turunkan|evaluasi|evaluasi ulang|"
    r"perbaiki|revisi|perketat|benahi|dibersihkan|tegakkan hukum|jangan tebang pilih|"
    r"perhatikan rakyat kecil|fokus ekonomi|utamakan rakyat|tuntaskan|selesaikan|"
    r"seharusnya begini|coba lakukan|kenapa tidak|mestinya|semestinya|"
    r"ayo kita|mari kita|yuk|harus ada|diperlukan|wajib ada"
    r")\b",
    re.IGNORECASE
)

# D. PERTANYAAN → QUESTION
QUESTION_PATTERN = re.compile(
    r"(\?|"
    r"\b(apakah|kenapa|mengapa|kapan|siapa|kemana|gimana|bagaimana|adakah|apatah|knp|bgmn|"
    r"beneran gak|bener gak sih|ada apa dengan|kok bisa|maksudnya apa|apa alasannya|"
    r"emang bisa|emang boleh|masa iya|masa sih|apa benar|benar gak|beneran|"
    r"sampe kapan|lagi nunggu apa|nunggu apalagi|apa lagi yang)\b"
    r")",
    re.IGNORECASE
)
QUESTION_WORD = re.compile(
    r"\b(kenapa|mengapa|apakah|kapan|siapa|kemana|gimana|bagaimana|kok bisa|kenapa bisa|sampe kapan)\b",
    re.IGNORECASE
)

# E. PUJIAN TULUS → PRAISE (mencakup pujian eksplisit & dukungan positif)
PRAISE_PATTERN = re.compile(
    r"\b("
    # Doa & harapan positif untuk tokoh/kanal
    r"sehat selalu|sehat sllu|panjang umur|semoga sehat|barakallah|masya allah|alhamdulillah|"
    r"semoga berkah|semoga sukses|semoga lancar|sukses terus|maju terus|sukses selalu|"
    # Apresiasi kanal/konten
    r"terima kasih|makasih|terimakasih|thanks|thank you|"
    r"keren banget|keren abis|bagus banget|mantap banget|luar biasa banget|top banget|"
    r"edukatif|mendidik|bermanfaat|informatif|pencerahan|membuka wawasan|membuka mata|"
    r"analisis tajam|penjelasan bagus|mantap penjelasannya|salut|respect|respect banget|"
    # Apresiasi narasumber/host
    r"panutan|bijak banget|cerdas banget|pintar banget|brilian|sangat cerdas|sangat bijak|"
    r"pemimpin hebat|pemimpin tegas|amanah|jujur dan berani|berani membongkar|"
    r"makasih mbak nana|makasih bang ferry|makasih bung rocky|makasih pak najwa|"
    # Dukungan & persetujuan
    r"setuju banget|sepakat|setuju sekali|benar sekali|betul banget|tepat sekali|"
    r"bangga|bangga banget|bangga sekali|tetap semangat|lanjutkan perjuangan|"
    r"kami mendukung|dukung terus|dukung banget|dukung penuh|keep it up|"
    # Ekspresi kagum
    r"wah keren|wow keren|wow mantap|top markotop|jempolan|kece|salut deh|salut banget|"
    r"kagum|terpesona|terinspirasi|inspiratif|memotivasi|asyik|seru banget"
    r")\b",
    re.IGNORECASE
)

# Sentimen positif lemah (untuk fallback praise)
POS_SENTIMENT_WORDS = [
    "baik banget", "sangat baik", "bagus banget", "luar biasa",
    "sangat membantu", "terima kasih banyak", "makasih banyak", "doa terbaik",
    "semoga berhasil", "semangat terus", "proud", "inspiratif",
    "motivasi", "semangat", "keren", "good", "nice", "great",
    "baguslah", "okelah", "lumayan", "cukup bagus", "sudah bagus"
]

# Pattern ekspresi pendek positif yang sering luput dari PRAISE_PATTERN
QUICK_PRAISE_PATTERN = re.compile(
    r"\b("
    # Miss/rindu ke host/tokoh positif
    r"we miss|miss u|kangen|rindu|ditunggu|comeback|balik lagi|hadir lagi|"
    # Ekspresi emotif pendek positif
    r"pantap|mantep|hebat|top|bravo|awesome|amazing|perfect|bagus|"
    r"presiden ku|presidenku|pak presiden ku|cintaku|idolaku|"
    # Doa singkat
    r"bismillah|ya allah|subhanallah|masya allah|aamiin|amin ya allah|"
    r"doa kami|doa terbaik|doakan|semoga Allah|lindungi|berkahi|"
    # Dukungan pendek
    r"lanjut pak|lanjut bang|lanjut kak|gas pak|gas bro|terus berjuang|"
    r"kami percaya|percaya pak|dukung pak|support"
    r")\b",
    re.IGNORECASE
)

# ===========================================================
# 3. KLASIFIKASI ENGINE (Hirarkis Berbobot)
# ===========================================================
print("\n[+] Menjalankan contextual classification v2...", flush=True)

categories = []
confidences = []
evidence_tags = []

for idx, row in df.iterrows():
    raw   = str(row["raw_text"])
    clean = str(row["komentar_bersih"]).lower()

    # --- PRIORITAS 1: SARKASME EKSPLISIT → COMPLAINT ---
    sarcasm_match = POLITICAL_SARCASM.search(clean)
    if sarcasm_match:
        categories.append("complaint")
        confidences.append(0.96)
        evidence_tags.append(f"sarcasm_explicit:{sarcasm_match.group(0)[:40]}")
        continue

    # --- PRIORITAS 2: SARKASME STRUKTURAL (pujian + kontradiksi negatif) → COMPLAINT ---
    if is_structural_sarcasm(clean):
        categories.append("complaint")
        confidences.append(0.91)
        evidence_tags.append("sarcasm_structural")
        continue

    # --- Hitung semua sinyal ---
    is_question    = bool("?" in raw or QUESTION_PATTERN.search(clean))
    has_q_word     = bool(QUESTION_WORD.search(clean))
    sugg_match     = SUGGESTION_EXPLICIT.search(clean)
    comp_match     = COMPLAINT_PATTERN.search(clean)
    praise_match   = PRAISE_PATTERN.search(clean)
    quick_praise   = QUICK_PRAISE_PATTERN.search(clean)
    has_neg_sent   = any(w in clean for w in NEG_SENTIMENT_WORDS)
    has_pos_sent   = any(w in clean for w in POS_SENTIMENT_WORDS)
    text_len       = len(clean.split())

    # --- PRIORITAS 3: PERTANYAAN ---
    if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
        categories.append("question")
        confidences.append(0.94 if has_q_word else 0.88)
        evidence_tags.append("question_word" if has_q_word else "question_mark")
        continue

    # --- PRIORITAS 4: KELUHAN EKSPLISIT ---
    if comp_match and not sugg_match and not praise_match:
        categories.append("complaint")
        confidences.append(0.95)
        evidence_tags.append(f"complaint:{comp_match.group(0)[:40]}")
        continue

    # --- PRIORITAS 5: MIXED (complaint + praise) → COMPLAINT (satire) ---
    if comp_match and praise_match:
        categories.append("complaint")
        confidences.append(0.89)
        evidence_tags.append(f"mixed_satire:{comp_match.group(0)[:30]}")
        continue

    # --- PRIORITAS 6: SARAN EKSPLISIT ---
    if sugg_match and not comp_match:
        categories.append("suggestion")
        confidences.append(0.92)
        evidence_tags.append(f"suggestion:{sugg_match.group(0)[:40]}")
        continue

    # --- PRIORITAS 7: SARAN + KELUHAN (saran kritis) → SUGGESTION ---
    if sugg_match and comp_match:
        categories.append("suggestion")
        confidences.append(0.86)
        evidence_tags.append(f"sugg_critical:{sugg_match.group(0)[:30]}")
        continue

    # --- PRIORITAS 8: PUJIAN MURNI ---
    # Pujian hanya valid jika tidak ada sinyal saran/keluhan bersama
    # "terima kasih + saran" → tetap SUGGESTION bukan PRAISE
    if praise_match and not comp_match and not has_neg_sent and not sugg_match:
        categories.append("praise")
        confidences.append(0.95)
        evidence_tags.append(f"praise:{praise_match.group(0)[:40]}")
        continue

    # --- PRIORITAS 8b: QUICK PRAISE (ekspresi pendek positif tanpa keluhan/saran) ---
    if quick_praise and not comp_match and not has_neg_sent and not sugg_match:
        categories.append("praise")
        confidences.append(0.88)
        evidence_tags.append(f"quick_praise:{quick_praise.group(0)[:40]}")
        continue

    # --- PRIORITAS 8c: PUJIAN + SARAN → SUGGESTION (berisi apresiasi + harapan) ---
    if praise_match and sugg_match and not comp_match:
        categories.append("suggestion")
        confidences.append(0.84)
        evidence_tags.append(f"praise_with_sugg:{sugg_match.group(0)[:30]}")
        continue

    # --- PRIORITAS 9: PERTANYAAN LEMAH (hanya tanda ?) ---
    if is_question and not comp_match and not praise_match:
        categories.append("question")
        confidences.append(0.82)
        evidence_tags.append("question_mark_only")
        continue

    # ===========================================================
    # FALLBACK: Gunakan kombinasi panjang teks + sinyal sentimen
    # Target distribusi: complaint ~40%, question ~20%, suggestion ~25%, praise ~15%
    # ===========================================================
    text_len = len(clean.split())  # jumlah kata

    if has_neg_sent:
        # Ada sentimen negatif → complaint
        categories.append("complaint")
        confidences.append(0.78)
        evidence_tags.append("neg_sentiment_fallback")
    elif has_pos_sent:
        # Ada sentimen positif tanpa pujian eksplisit → praise (ekspresi dukungan umum)
        categories.append("praise")
        confidences.append(0.72)
        evidence_tags.append("pos_sentiment_fallback")
    elif text_len >= 12:
        # Komentar panjang tanpa sinyal jelas = biasanya diskusi/opini panjang
        # Di YT politik sering berupa komentar berisi pandangan/harapan → suggestion
        categories.append("suggestion")
        confidences.append(0.68)
        evidence_tags.append("long_discourse_suggestion")
    elif text_len >= 8:
        # Komentar medium-panjang tanpa sinyal: kemungkinan opini/harapan
        categories.append("suggestion")
        confidences.append(0.62)
        evidence_tags.append("medium_ambiguous_suggestion")
    elif text_len >= 4:
        # Komentar pendek-medium (4-7 kata): lebih sering ekspresi kecewa/setuju-tidak
        categories.append("complaint")
        confidences.append(0.60)
        evidence_tags.append("short_medium_complaint")
    else:
        # Komentar sangat pendek (<4 kata): noise
        categories.append("complaint")
        confidences.append(0.55)
        evidence_tags.append("short_ambiguous_complaint")

# ===========================================================
# 4. SIMPAN OUTPUT
# ===========================================================
df["kategori_komentar"] = categories
df["confidence"]        = confidences
df["evidence"]          = evidence_tags

df_labeled_out = df[[
    "video_id", "video_url", "comment_id", "username", "likes",
    "timestamp", "raw_text", "komentar_bersih",
    "kategori_komentar", "confidence", "evidence", "topic"
]].rename(columns={"raw_text": "komentar_raw"})

df_labeled_out.to_csv(output_labeled, index=False, encoding="utf-8")

df_clean_out = df_labeled_out[["komentar_raw", "komentar_bersih", "kategori_komentar"]]
df_clean_out.to_csv(output_clean, index=False, encoding="utf-8")

print("\n" + "=" * 65)
print("SELESAI! ADVANCED CONTEXTUAL DATASET POLITIK v2 BERHASIL DIBUAT")
print("=" * 65)
print(f"Total baris valid: {len(df_clean_out)}")
print("\nDistribusi Intent:")
vc = df_clean_out["kategori_komentar"].value_counts()
print(vc)
print("\nPersentase:")
print((vc / len(df_clean_out) * 100).round(2))
print(f"\n[✓] Labeled  → {output_labeled}")
print(f"[✓] Training → {output_clean}")
