import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_ekonomi_keuangan_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_ekonomi_keuangan_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_ekonomi_keuangan_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN EKONOMI & KEUANGAN")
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
    # PATTERNS DOMAIN EKONOMI, KEUANGAN, INVESTASI & KERJA
    # -----------------------------------------------------------

    # A. SARKASME / SATIRE EKONOMI & FINANSIAL -> COMPLAINT
    EKONOMI_SARCASM = re.compile(
        r"\b("
        r"kaya dari trading katanya|gaji 2 digit mimpi|stress test rakyat|rakyat disuruh prihatin|"
        r"rakyat disuruh hemat|pejabat flexing|pejabat foya|welcome to 1998|rupiah to the moon|to the ground|"
        r"konoha|wakanda|pajak mencekik|rakyat diperas|rakyat buntung|pajak dinaikin gaji jalan di tempat|"
        r"investasi bodong|pom pom|cuci piring|beli di pucuk|sangkut abadi|boncos berjamaah|"
        r"rugi bandar|makan tabungan|menabung pangkal miskin|inflasi membakar|omong kosong pejabat|"
        r"selamat menikmati|nikmati pilihanmu|cari panggung|tebar pesona|koar koar|omon omon|"
        r"pakar abal abal|ekonom abal abal|pakar gadungan|lucu negeri ini|dagelan"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(bagus|hebat|keren|mantap|kaya|sukses|cuan|profit|mudah|gampang|untung|paham|pintar|cerdas)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(boncos|rugi|sangkut|miskin|bangkrut|phk|utang|pinjol|pajak|hilang|habis|judi|scam|bodong|keliru|blunder|salah|ngawur|ngaco)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK / MASALAH FINANSIAL & KEBIJAKAN (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        r"boncos|sangkut|rugi|kebobolan|tekor|bangkrut|miskin|kemiskinan|pailit|likuidasi|"
        r"phk|pengangguran|nganggur|susah cari kerja|loker palsu|gaji kecil|gaji umr|upah murah|"
        r"daya beli turun|harga mahal|daya beli anjlok|rupiah anjlok|rupiah melemah|inflasi tinggi|"
        r"pajak naik|ppn naik|ppn 12|tapera|potongan gaji|beban hidup|biaya hidup mahal|terjepit|"
        r"sandwich generation|generasi sandwich|utang menumpuk|terjerat pinjol|pinjol ilegal|judol|"
        r"judi online|scam|penipuan|skema ponzi|manipulasi pasar|bandar jahat|dikeruk|kebijakan ngawur|"
        r"krisis moneter|resesi|stagflasi|defisit|utang negara|bunga tinggi|kredit macet|"
        r"kecewa|berat banget|tersiksa|pusing|stres|stress|suram|hancur|parah|bencana finansial|"
        # Kritik personal / pejabat / kebijakan ekonomi makro
        r"gak paham|ga paham|tidak paham|kurang paham|keliru|kekeliruan|blunder|salah besar|ngawur|"
        r"ngaco|menyesatkan|pembodohan|cari panggung|tebar pesona|koar koar|omong kosong|omon omon|"
        r"dipecat|korupsi|koruptor|skarat|kolaps|ambruk|terpuruk|merosot|ancur|bobrok|rusak|"
        r"kebijakan konyol|kebijakan buruk|merugikan rakyat|rakyat sengsara|percuma|sia sia"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "susah", "berat", "rugi", "boncos", "hancur", "parah", "kecewa", "sakit", "stres",
        "pusing", "habis", "gagal", "ancaman", "suram", "nggak masuk akal", "ga masuk akal",
        "tekor", "tertekan", "khawatir", "takut", "cemas", "bingung makan apa", "keliru",
        "salah langkah", "salah besar", "ngawur", "ngaco", "amburadul", "percuma", "skarat"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN / REKOMENDASI / REQUEST KONTEN (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        r"sebaiknya|seharusnya|harusnya|saran saya|saran kami|usul saya|usul kami|"
        r"mohon|tolong|mending|mendingan|lebih baik jika|rekomendasi|rekomendasikan|"
        r"alokasikan|sisihkan|diversifikasi|diversifikasikan|taruh di|investasikan ke|"
        r"beli emas|nabung emas|sbn|reksadana|deposito|saham bluechip|dana darurat|"
        r"hemat|kurangi pengeluaran|catat keuangan|bikin anggaran|budgeting|"
        r"pemerintah harus|bi harus|sri mulyani harus|turunkan pajak|pangkas anggaran|"
        r"next bahas|bahas dong|request dong|bikin part 2|tolong undang|undang lagi|"
        r"coba ulas|coba review|buat video tentang|harus ada edukasi|perlu regulasi"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN FINANSIAL / KONSULTASI (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|kemana|gimana|bagaimana|adakah|knp|bgmn|"
        r"mending mana|bagusan mana|pilih mana|worth it gak|worth it ga|beneran bisa|"
        r"gimana caranya|cara mulainya gimana|minimal modal berapa|aman gak|legal gak|"
        r"kira kira kapan|apa efeknya|apa dampaknya|harus mulai dari mana)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|siapa|kemana|gimana|bagaimana|mending mana|aman gak|berapa)\b",
        re.IGNORECASE
    )

    # E. PUJIAN / APRESIASI EDUKASI & KONTEN (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Pujian kualitas konten edukasi
        r"daging semua|daging banget|full daging|bergizi banget|insightful|sangat insightful|"
        r"edukatif|sangat mendidik|bermanfaat banget|sangat bermanfaat|ilmu baru|nambah wawasan|"
        r"melek finansial|terbuka pikiranku|buka mata|pencerahan|penjelasan jelas|mudah dipahami|"
        r"enak didengar|penyampaian runtut|keren banget pembahasannya|analisis mantap|"
        # Apresiasi kreator & narasumber
        r"terima kasih kak felicia|makasih kak felicia|terima kasih bang radit|makasih bang radit|"
        r"terima kasih dok|makasih dokter tirta|terima kasih pak tom|makasih om tom|salut|"
        r"panutan|idola|cerdas banget|narasumber berbobot|kolaborasi terbaik|podcats terbaik|"
        # Doa & harapan positif
        r"terima kasih ilmunya|makasih ilmunya|makasih banyak|terimakasih banyak|thanks ilmunya|"
        r"sehat selalu|sukses selalu|panjang umur|semoga berkah|barakallah|alhamdulillah|"
        r"tetap semangat|maju terus|sukses terus|keep inspiring|great content"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"keren|mantap|mantul|top|juara|the best|salut|respect|terbaik|good job|bagus banget|"
        r"setuju banget|sepakat|bermanfaat|suka banget|love it|sukses|berkah|terbantu"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "membantu", "bermanfaat", "bagus", "keren", "terbantu", "senang", "cuan", "untung",
        "makasih", "terima kasih", "semangat", "hebat", "sukses", "berkah"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Ekonomi)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme finansial -> COMPLAINT
        sarcasm_match = EKONOMI_SARCASM.search(clean)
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
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan finansial / konsultasi
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_financial")
            continue

        # Prioritas 3: Pujian konten murni (di video edukasi finansial, pujian sangat umum)
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_edu:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan / masalah finansial eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_fin:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran eksplisit (alokasi dana, request konten, dll)
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_fin:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed satire / komplain + pujian
        if comp_match and praise_match:
            categories.append("complaint")
            confidences.append(0.88)
            evidence_tags.append("mixed_complaint_praise")
            continue

        # Prioritas 7: Saran kritis (saran + keluhan)
        if sugg_match and comp_match:
            categories.append("suggestion")
            confidences.append(0.86)
            evidence_tags.append("sugg_critical")
            continue

        # Prioritas 8: Pujian singkat (quick praise)
        if quick_praise and not comp_match and not has_neg_sent and not sugg_match:
            categories.append("praise")
            confidences.append(0.88)
            evidence_tags.append(f"quick_praise:{quick_praise.group(0)[:30]}")
            continue

        # Prioritas 9: Pertanyaan syntax lemah
        if is_question and not comp_match and not praise_match:
            categories.append("question")
            confidences.append(0.82)
            evidence_tags.append("question_mark_only")
            continue

        # Fallback seimbang (berdasarkan karakteristik channel edukasi finansial):
        is_fin_term = bool(re.search(r"\b(saham|etf|reksadana|reksa dana|crypto|kripto|bitcoin|btc|emas|sbn|ori|deposito|ajaib|bibit|pluang|bareksa|dca|investasi|invest|nabung|portofolio|dividen|cuan|passive income|bunga)\b", clean))
        has_critique_marker = bool(re.search(r"\b(tapi|padahal|namun|sayangnya|cuma|cuman|malah|justru|ironis|percuma|sia sia|sayang sekali|gak bakal|ga bakal|mustahil)\b", clean))

        if has_neg_sent:
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment_fallback")
        elif has_pos_sent and not has_critique_marker:
            categories.append("praise")
            confidences.append(0.75)
            evidence_tags.append("pos_sentiment_fallback")
        elif has_critique_marker:
            # Ada kontras/skeptisisme ("tapi", "cuma", "padahal") -> COMPLAINT (kritik netizen)
            categories.append("complaint")
            confidences.append(0.74)
            evidence_tags.append("critique_marker_complaint")
        elif is_fin_term:
            categories.append("suggestion")
            confidences.append(0.72)
            evidence_tags.append("fin_instrument_sharing_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_reflection_suggestion")
        elif text_len >= 5:
            # Medium komentar: di video ekonomi campuran antara komplain & opini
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
    print("SELESAI! ADVANCED CONTEXTUAL DATASET EKONOMI BERHASIL DIBUAT")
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

