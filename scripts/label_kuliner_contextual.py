import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_kuliner_makanan_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_kuliner_makanan_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_kuliner_makanan_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN KULINER & MAKANAN")
    print(f"Input: {input_raw}")
    print("=" * 65)

    if not input_raw.exists():
        print(f"[ERR] File {input_raw} tidak ditemukan!")
        sys.exit(1)

    df = pd.read_csv(input_raw)
    print(f"Data mentah terbaca: {len(df)} baris.", flush=True)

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

    # -----------------------------------------------------------
    # PATTERNS DOMAIN KULINER, MAKANAN, RESTO & FOOD VLOGGER
    # -----------------------------------------------------------

    # A. SARKASME / SATIRE KULINER -> COMPLAINT
    KULINER_SARCASM = re.compile(
        r"\b("
        r"minyak oli|oli bekas|goreng pake oli|sad food|makanan sad|porsi kurcaci|porsi liliput|"
        r"daging secuil|tepung krispi bumbu ayam|bumbu micin seember|bisa cuci darah|"
        r"langsung kolesterol|langsung diabetes|lambung bergetar|lambung menangis|"
        r"jebakan betmen|jebakan batman|makan minyak bonus ayam|harganya gak ngotak|"
        r"wisata lambung ekstrim|antri berjam jam rasa standar"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(enak|sedap|mantap|rame|viral|bagus|keliatan enak|menggoda)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(hambar|asin|mahal|zonk|kecewa|jorok|kotor|alot|keras|sedikit|pelit|lama|judes)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK RASA, HARGA, PORSI, KEBERSIHAN (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        # Isu rasa & kualitas
        r"hambar|keasinan|asin banget|kemanisan|manis banget|bau amis|bau bangkai|alot banget|"
        r"alot|keras|bantat|gosong|basi|asem|kecut|berminyak parah|minyak jelantah|bikin enek|"
        r"enek|eneg|muntah|mual|gak enak|ga enak|kurang enak|rasanya aneh|hambar bgt|"
        # Isu kesehatan, kebersihan & higienitas
        r"kolesterol|kolestrol|diabetes|hipertensi|hypertensi|darah tinggi|kanker|kanser|"
        r"penyakit|bahaya|ngeri|ngeri banget|serem|bisa jantungan|kotor|jorok|ada rambut|"
        r"ada bulu|ada kecoa|ada lalat|banyak lalat|gak higienis|ga higienis|kualitas belakangan|"
        # Isu porsi & harga
        r"mahal banget|kemahalan|overprice|gak worth it|ga worth it|porsi dikit|porsi seuprit|"
        r"porsi seiprit|dagingnya dikit|pelit banget|pelit bumbu|banyakan tepung|zonk|kecewa berat|"
        # Isu pelayanan
        r"pelayanan jelek|pelayanan lambat|pelayan judes|pelayan jutek|nunggu lama banget|lelet"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "hambar", "kecewa", "jelek", "mahal", "zonk", "kotor", "jorok", "alot", "keras",
        "muntah", "mual", "eneg", "enek", "rugi", "rusak", "parah", "basi", "gosong",
        "kapok", "pelit", "lama", "judes", "jutek", "kemahalan", "keasinan", "bahaya", "ngeri"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN / REKOMENDASI MENU & REQUEST KULINER (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        # Rekomendasi cara makan & menu
        r"mending|mendingan|lebih baik|sebaiknya|seharusnya|harusnya|saran saya|saran gua|"
        r"rekomendasi|rekomendasikan|pesen yang|pesan yang|coba menu|paling enak kalau|"
        r"tambahin jeruk nipis|minta kuah dipisah|campur sambel|jangan pake|kurangi micin|"
        r"perbaiki kebersihan|tingkatkan pelayanan|dibersihkan|jaga higienitas|"
        # Request tempat & kolaborasi ke food vlogger
        r"bang coba ke|coba mampir|next coba|next review|review dong|coba review|"
        r"tolong review|request makanan|request mukbang|request|cobain kuliner|mampir ke warung|ada di daerah|"
        r"coba dateng ke|rekomendasi kuliner di|bang nex coba|bang tanboy coba|mamank coba|"
        r"please collab|collab sama|collab dong|colab sama|cobain dong|bikin konten"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN LOKASI, HARGA & HALAL (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|gimana|bagaimana|adakah|knp|bgmn|"
        r"lokasinya dimana|dimana ya|buka jam berapa|tutup jam berapa|harganya berapa|"
        r"seporsi berapa|halal gak|halal ga|ada cabang gak|cabangnya dimana|ada parkiran gak|"
        r"masih rame gak|bisa pesan online|ada di gofood|ada di grabfood|worth it gak)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|dimana|gimana|bagaimana|berapa|halal gak|buka jam)\b",
        re.IGNORECASE
    )

    # E. PUJIAN RASA, PORSI & FOOD VLOGGER (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Pujian rasa & porsi
        r"enak banget|sedap banget|mantap jiwa|gurih nampol|pedas nampol|pedes nampol|"
        r"bumbunya medok|meresap sampai ke tulang|bikin ngiler|ngiler parah|bikin laper|"
        r"bikin lapar|porsinya kuli|porsi barbar|porsi melimpah|kenyang banget|murah meriah|"
        r"juara rasanya|the best rasanya|worth it banget|nagih banget|lezat banget|"
        # Apresiasi kreator (Tanboy Kun, Nex Carlos, Mamank Kuliner)
        r"tanboy kun|nex carlos|mamank kuliner|boengkoes|mamen|juara mamen|"
        r"review paling jujur|review jujur banget|nonton malem malem bikin laper|"
        r"selalu terhibur|mukbang terkuat|selera nusantara|makasih rekomendasinya|"
        r"terima kasih bang|makasih infonya|sukses terus bang"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"enak|sedap|mantap|mantul|gurih|nagih|ngiler|laper|juara|the best|nikmat|"
        r"lezat|maknyus|top|jos|gokil|puas|barbar|respect"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "enak", "sedap", "mantap", "gurih", "nagih", "ngiler", "laper", "lezat", "nikmat",
        "maknyus", "kenyang", "puas", "murah", "suka", "terbantu", "makasih", "hebat"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Kuliner)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme kuliner -> COMPLAINT
        sarcasm_match = KULINER_SARCASM.search(clean)
        if sarcasm_match:
            categories.append("complaint")
            confidences.append(0.96)
            evidence_tags.append(f"sarcasm_explicit:{sarcasm_match.group(0)[:40]}")
            continue

        if is_structural_sarcasm(clean):
            categories.append("complaint")
            confidences.append(0.91)
            evidence_tags.append("sarcasm_structural")
            continue

        is_question = bool("?" in raw or QUESTION_PATTERN.search(clean))
        has_q_word = bool(QUESTION_WORD.search(clean))
        sugg_match = SUGGESTION_EXPLICIT.search(clean)
        comp_match = COMPLAINT_PATTERN.search(clean)
        praise_match = PRAISE_PATTERN.search(clean)
        quick_praise = QUICK_PRAISE_PATTERN.search(clean)
        has_neg_sent = bool(NEG_SENTIMENT_PATTERN.search(clean))
        has_pos_sent = any(w in clean for w in POS_SENTIMENT_WORDS)
        has_critique_marker = bool(re.search(r"\b(tapi|padahal|sayangnya|cuma|cuman|malah|justru|kok|sayang banget)\b", clean))
        has_hope = bool(re.search(r"\b(semoga|moga|harusny|harusnya|mending|coba)\b", clean))
        is_kuliner_term = bool(re.search(r"\b(makan|makanan|nasi|ayam|sambal|sambel|kuah|bumbu|daging|warung|resto|cabang|harga|porsi|pedas|pedes|manis|asin|gurih|minyak)\b", clean))
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan lokasi / harga / kehalalan
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_kuliner")
            continue

        # Prioritas 3: Pujian eksplisit rasa / porsi / kreator
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_kuliner:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan rasa / kebersihan / harga eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_kuliner:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran menu / rekomendasi / request kuliner eksplisit
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_kuliner:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed pujian + celaan -> COMPLAINT
        if comp_match and praise_match:
            categories.append("complaint")
            confidences.append(0.88)
            evidence_tags.append("mixed_complaint_praise")
            continue

        # Prioritas 7: Saran kritis (saran + keluhan ke resto)
        if sugg_match and comp_match:
            categories.append("suggestion")
            confidences.append(0.86)
            evidence_tags.append("sugg_critical")
            continue

        # Prioritas 8: Quick praise
        if quick_praise and not comp_match and not has_neg_sent and not sugg_match and not has_critique_marker and not has_hope:
            categories.append("praise")
            confidences.append(0.88)
            evidence_tags.append(f"quick_praise:{quick_praise.group(0)[:30]}")
            continue

        # Prioritas 9: Pertanyaan syntax lemah (?)
        if is_question and not comp_match and not praise_match:
            categories.append("question")
            confidences.append(0.82)
            evidence_tags.append("question_mark_only")
            continue

        # Fallback seimbang (Karakteristik Komentar Kuliner & Food Vlog):
        has_request = bool(re.search(r"\b(request|plis|please|collab|colab|dong bang|bang coba|cobain dong|next dong|bikin konten)\b", clean))
        has_appetite_praise = bool(re.search(r"\b(enak|mantap|sedap|gurih|ngiler|laper|lapar|kenyang|juara|maknyus|lezat|nikmat|pengen|mau|ngiler banget|bikin laper|bikin ngiler|suka|mantul)\b", clean))
        has_health_critique = bool(re.search(r"\b(minyak|hitam|gosong|serem|ngeri|kolesterol|kolestrol|darah tinggi|diabetes|bakteri|kuman|lambung|kanker|kotor|jorok|penyakit|jeli|jelantah)\b", clean))

        if has_neg_sent:
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment_fallback")
        elif has_pos_sent and not has_critique_marker and not has_hope and not has_request:
            categories.append("praise")
            confidences.append(0.75)
            evidence_tags.append("pos_sentiment_fallback")
        elif has_critique_marker or has_health_critique:
            categories.append("complaint")
            confidences.append(0.74)
            evidence_tags.append("critique_marker_complaint")
        elif has_hope or has_request:
            categories.append("suggestion")
            confidences.append(0.72)
            evidence_tags.append("request_hope_fallback_sugg")
        elif is_kuliner_term and text_len >= 8:
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("kuliner_discussion_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_discourse_sugg")
        elif text_len >= 4:
            if has_appetite_praise:
                categories.append("praise")
                confidences.append(0.65)
                evidence_tags.append("medium_appetite_praise")
            else:
                categories.append("suggestion")
                confidences.append(0.60)
                evidence_tags.append("medium_discourse_sugg")
        else:
            categories.append("praise")
            confidences.append(0.58)
            evidence_tags.append("short_appreciation_fallback")

    df["kategori_komentar"] = categories
    df["confidence"] = confidences
    df["evidence"] = evidence_tags

    df_labeled_out = df[[
        "video_id", "video_url", "comment_id", "username", "likes",
        "timestamp", "raw_text", "komentar_bersih",
        "kategori_komentar", "confidence", "evidence", "topic"
    ]].rename(columns={"raw_text": "komentar_raw"})

    df_labeled_out.to_csv(output_labeled, index=False, encoding="utf-8")

    df_clean_out = df_labeled_out[["komentar_raw", "komentar_bersih", "kategori_komentar"]]
    df_clean_out.to_csv(output_clean, index=False, encoding="utf-8")

    print("\n" + "=" * 65)
    print("SELESAI! ADVANCED CONTEXTUAL DATASET KULINER BERHASIL DIBUAT")
    print("=" * 65)
    print(f"Total baris valid: {len(df_clean_out)}")
    print("\nDistribusi Intent:")
    vc = df_clean_out["kategori_komentar"].value_counts()
    print(vc)
    print("\nPersentase:")
    print((vc / len(df_clean_out) * 100).round(2))
    print(f"\n[✓] Labeled  -> {output_labeled}")
    print(f"[✓] Training -> {output_clean}")

if __name__ == "__main__":
    run_labeling()
