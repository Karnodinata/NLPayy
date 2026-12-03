import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_gadget_teknologi_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_gadget_teknologi_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_gadget_teknologi_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN TEKNOLOGI & GADGET")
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
    # PATTERNS DOMAIN TEKNOLOGI, GADGET, HARDWARE & LAPTOP
    # -----------------------------------------------------------

    # A. SARKASME / SATIRE TECH NETIZEN -> COMPLAINT
    GADGET_SARCASM = re.compile(
        r"\b("
        r"goreng telur|bisa buat masak|kipas jet|pesawat tempur|beli kardus doang|"
        r"inovasi mundur|inovasi tiada henti naikin harga|apple kroasia|hp ghaib|barang ghaib|"
        r"sampahnya sampah|ampas|barang ampas|spek purba|chipset purba|chipset sejuta umat|"
        r"gimmick doang|cuma gimmick|overprice parah|kemahalan parah|sunat fitur|"
        r"ramah lingkungan katanya|jual charger terpisah|teknologi alien|hebat dinastinya"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(bagus|keren|mantap|kencang|kenceng|hebat|flagship|cakep|mewah)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(panas|overheat|throttling|boros|burik|lag|frame drop|mahal|kentang|plastik|rusak|cacat|sunat)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK HARDWARE, GADGET & HARGA (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        # Isu teknis / performa
        r"overheat|panas banget|throttling|throttle|boros baterai|batre boros|baterai bocor|"
        r"batre bocor|ghost touch|greenline|green line|dead pixel|backlight bleed|bleed|"
        r"lag|lag parah|frame drop|drop fps|stuttering|patah patah|ngefreeze|freeze|crash|"
        r"bug|banyak bug|bloatware|iklan os|iklan mulu|kamera burik|kamera jelek|kamera ampas|"
        r"kualitas jelek|ringkih|plastik murah|engsel kendor|engsel patah|coil whine|"
        r"kipas bising|berisik banget|layar buram|warna kusam|audio mendem|speaker cempreng|"
        # Isu pasar / harga / downgrade
        r"overprice|operprice|kemahalan|mahal banget|harga gak ngotak|harga ga ngotak|"
        r"spek kentang|spek ampas|downgrade|disunat|fitur disunat|tanpa charger|no charger|"
        r"tanpa jack|emmc|rebrand|rebranding|ganti casing|cacat pabrik|rusak|mati total|"
        r"purna jual jelek|aftersales buruk|garansi dipersulit|service center lama|kecewa berat"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "panas", "boros", "lag", "parah", "kecewa", "jelek", "rusak", "mahal", "kemahalan",
        "cacat", "burik", "kentang", "ampas", "sampah", "hancur", "menyesal", "zonk",
        "rugi", "lemah", "lemot", "lelet", "ancur", "ribet", "berisik", "susah", "berat",
        "ngelag", "batal beli", "gak mampu", "ga mampu", "gak kebeli", "ga kebeli"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN / REKOMENDASI PEMBELIAN / REQUEST REVIEW (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        # Saran pembelian & komparasi
        r"mending|mendingan|lebih baik|sebaiknya|seharusnya|harusnya|saran saya|saran kami|"
        r"saranin|saranin dong|rekomendasi|rekomendasikan|rekomendasiin|worth it|lebih worth|ambil varian|beli yang|pilih yang|"
        r"tunggu diskon|tunggu turun harga|tunggu seri|mending rakit|mending beli bekas|"
        r"update bios|undervolt|ganti thermal paste|tambah ram|tambah ssd|"
        # Request konten review / tes
        r"coba dong|review dong|bahas dong|coba tes|coba bandingkan|compare dong|adu sama|"
        r"next bahas|bikin video|tes genshin|tes rendering|blind test|coba review|"
        r"tolong bahas|tolong review|request review|request laptop|tolong rekomendasi"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN SPESIFIKASI / KONSULTASI PEMBELIAN (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|gimana|bagaimana|adakah|knp|bgmn|"
        r"mending mana|bagusan mana|pilih mana|worth it gak|worth it ga|beneran bisa|"
        r"bisa upgrade gak|ada slot ssd|support bypass|dapet charger gak|layarnya ips apa oled|"
        r"suhunya tembus berapa|kuat genshin gak|tahan berapa jam|berapa harganya|garansi resmi gak)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|siapa|gimana|bagaimana|mending mana|worth it gak|bisa upgrade|berapa)\b",
        re.IGNORECASE
    )

    # E. PUJIAN REVIEWER & PRODUK (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Apresiasi kreator
        r"bang david|om dedy|jagat review|bang dika|om alva|gtid|youtuber cupu|"
        r"review terlengkap|review paling jujur|penjelasan to the point|sangat detail|"
        r"visual mantap|sinematografi keren|audio jernih|sangat membantu|makasih rekomendasinya|"
        r"terima kasih bang|makasih infonya|makasih bang david|thanks bang|salut|"
        # Apresiasi produk
        r"laptop idaman|hp idaman|cakep banget|desainnya mewah|build quality mantap|"
        r"kenceng banget|performa gila|adem banget|suhu adem|baterai awet|batre awet|"
        r"layar jernih|kamera jernih|worth it banget|value for money|best budget|price to performance|"
        r"sempurna|juara|the best|mantap pol|keren parah|respect"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"keren|mantap|mantul|top|juara|cakep|adem|kenceng|gokil|edan|gahar|solid|"
        r"respect|the best|bagus|menarik|suka banget|love it|sukses terus"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "bagus", "keren", "mantap", "cakep", "adem", "kenceng", "gahar", "rapi", "suka",
        "terbantu", "makasih", "terima kasih", "hebat", "terbaik", "puas", "nyaman"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Gadget & Tekno)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme hardware/gadget -> COMPLAINT
        sarcasm_match = GADGET_SARCASM.search(clean)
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
        has_critique_marker = bool(re.search(r"\b(tapi|padahal|sayangnya|cuma|cuman|malah|justru|kok|sayang banget|sayang baru|gak guna|ga guna)\b", clean))
        is_gadget_term = bool(re.search(r"\b(hp|laptop|pc|monitor|kamera|iphone|ipad|samsung|xiaomi|poco|infinix|iqoo|asus|lenovo|acer|msi|intel|amd|ryzen|snapdragon|mediatek|dimensity|rtx|ram|ssd|baterai)\b", clean))
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan spesifikasi / konsultasi beli
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_spec")
            continue

        # Prioritas 3: Pujian eksplisit
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_tech:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan / kritik teknis eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_tech:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran pembelian eksplisit / request review
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_tech:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed komplain + pujian -> COMPLAINT (misal: desain bagus tapi panas)
        if comp_match and praise_match:
            categories.append("complaint")
            confidences.append(0.88)
            evidence_tags.append("mixed_complaint_praise")
            continue

        # Prioritas 7: Saran kritis (saran + kritik ke brand)
        if sugg_match and comp_match:
            categories.append("suggestion")
            confidences.append(0.86)
            evidence_tags.append("sugg_critical")
            continue

        # Prioritas 8: Quick praise (hanya jika murni positif tanpa kontras 'tapi/sayang')
        if quick_praise and not comp_match and not has_neg_sent and not sugg_match and not has_critique_marker:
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

        # Fallback seimbang (Karakteristik Video Gadget):
        if has_neg_sent:
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment_fallback")
        elif has_pos_sent and not has_critique_marker:
            categories.append("praise")
            confidences.append(0.75)
            evidence_tags.append("pos_sentiment_fallback")
        elif has_critique_marker:
            categories.append("complaint")
            confidences.append(0.74)
            evidence_tags.append("critique_marker_complaint")
        elif is_gadget_term and text_len >= 8:
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("gadget_discussion_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_discourse_sugg")
        elif text_len >= 5:
            categories.append("complaint")
            confidences.append(0.60)
            evidence_tags.append("medium_discourse_complaint")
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
    print("SELESAI! ADVANCED CONTEXTUAL DATASET GADGET BERHASIL DIBUAT")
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

