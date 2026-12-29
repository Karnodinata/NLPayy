import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_olahraga_kebugaran_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_olahraga_kebugaran_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_olahraga_kebugaran_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN OLAHRAGA & KEBUGARAN")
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
    # PATTERNS DOMAIN OLAHRAGA, SEPAK BOLA, RUNNING & COMBAT SPORTS
    # -----------------------------------------------------------

    # A. SARKASME OLAHRAGA & KOMUNITAS -> COMPLAINT
    SPORT_SARCASM = re.compile(
        r"\b("
        r"wasit bayaran|mafia bola|joki strava|lari cuma buat konten|lari ajang pamer|"
        r"fomo lari|fomo running|passing ke burung|tendangan antar benua|bek rasa penyerang lawan|"
        r"pelatih tarkam|mental tarkam|local pride berlebihan|local pride buta|pemain titipan|"
        r"boring fight|peluk pelukan di oktagon|diving manja|sandiwara wasit"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(jago|hebat|pro|gg|keren|mantap|pemain bagus|timnas|garuda|juara)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(blunder|bapuk|loyo|kalah|kebobolan|titipan|curang|beban|afk|ego|cedera)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK PERFORMA, WASIT, TAKTIK & CEDERA (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        # Keluhan sepak bola / timnas
        r"wasit curang|wasit berat sebelah|mafia|blunder konyol|blunder parah|passing ngaco|"
        r"finishing bapuk|finishing ampas|buang peluang|stamina loyo|fisik kedodoran|loyo banget|"
        r"kebobolan menit akhir|kalah telak|dibantai|kena comeback|taktik miskin|taktik buntu|"
        r"pelatih miskin taktik|pemain titipan|local pride|main kasar|tackle brutal|kartu merah konyol|"
        # Keluhan lari, gym & cedera
        r"cedera lutut|cedera parah|shin splints|otot robek|doms parah|overtraining|ego lifting|"
        r"joki strava|fomo lari|ajang gengsi|pamer lari|sepatu overprice|kapok lari|sakit pinggang|"
        # Keluhan basket & UFC
        r"boring fight|keputusan juri aneh|diving|flop|curang|kecewa berat"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "kalah", "blunder", "bapuk", "kecewa", "loyo", "cedera", "sakit", "parah", "jelek",
        "rusak", "cacat", "ampas", "rugi", "curang", "emosi", "kesal", "hancur", "terpuruk"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN TAKTIK, KESEHATAN, RECOVERY & TIPS OLAHRAGA (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        # Taktik & pemain
        r"mending|mendingan|lebih baik|sebaiknya|seharusnya|harusnya|saran saya|saran gua|"
        r"formasi|ganti pemain|rotasi pemain|cadanganin|tarik keluar|mainkan|pasang di|"
        r"fokus defense|pressing ketat|counter attack|umpan pendek|umpan terobosan|"
        r"pertahankan pelatih|evaluasi taktik|pembenahan fisik|"
        # Tips kebugaran, lari & recovery
        r"stretching|pemanasan|pendinginan|cadence dinaikin|perbaiki form lari|pace jangan nafsu|"
        r"recovery tidur|tingkatkan protein|konsumsi whey|baca jurnal|konsultasi dokter|"
        r"jangan ego lifting|tahap recovery|istirahatkan otot|minum air yang cukup"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN JADWAL, CEDERA & ATURAN (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|gimana|bagaimana|adakah|knp|bgmn|"
        r"kapan tanding|kapan main|jam berapa mainnya|siarannya di tv mana|leg kedua kapan|"
        r"sepatu lari yang cocok|kaki flat foot|berapa gram protein|shin splints sembuh berapa lama|"
        r"kenapa aturan diubah|siapa yang menang|skor akhirnya berapa|apa penyebabnya)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|siapa|gimana|bagaimana|jam berapa|berapa gram|kapan tanding)\b",
        re.IGNORECASE
    )

    # E. PUJIAN TIMNAS, ATLET, DOKTER & SEMANGAT JUANG (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Pujian timnas & sepak bola
        r"terima kasih timnas|makasih timnas|timnas garuda|garuda di dadaku|bangga timnas|"
        r"bangga banget sama timnas|mental juara|perjuangan luar biasa|main ngotot|militan|"
        r"gol spektakuler|gol roket|save kiper dewa|save krusial|kelas dunia|paten banget|"
        r"coach justin|jus indo|salut buat timnas|respect timnas|kita bangga|"
        # Pujian kebugaran, dokter & combat sports
        r"dr tirta|dokter tirta|dr maria|dr adrian|ilmunya daging|penjelasan sangat edukatif|"
        r"sangat bermanfaat|terbuka wawasan|panutan hidup sehat|fisik luar biasa|knockout brutal|"
        r"kuncian dewa|goat sejati|legenda hidup|keren banget|respect|salut banget"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"garuda|bangga|salut|respect|keren|mantap|mantul|juara|the best|goat|gg|ggwp|"
        r"gokil|edan|gahar|solid|terbaik|bermanfaat|inspiratif|semangat"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "bangga", "salut", "respect", "keren", "mantap", "juara", "gokil", "hebat", "terbaik",
        "semangat", "bermanfaat", "terbantu", "makasih", "terima kasih", "puas", "sehat"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Olahraga)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme olahraga -> COMPLAINT
        sarcasm_match = SPORT_SARCASM.search(clean)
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
        has_sports_praise = bool(re.search(r"\b(garuda|bangga|salut|respect|keren|mantap|juara|goat|edukatif|terima kasih|makasih|bermanfaat)\b", clean))
        is_sport_term = bool(re.search(r"\b(timnas|garuda|pelatih|pemain|bola|lari|running|marathon|gym|otot|recovery|wasit|ufc|nba|basket|pace)\b", clean))
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan teknis / jadwal
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_sport")
            continue

        # Prioritas 3: Pujian eksplisit timnas / atlet / dokter
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_sport:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan / kritik performa & cedera eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_sport:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran taktik & kebugaran eksplisit
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_sport:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed pujian + celaan -> COMPLAINT
        if comp_match and praise_match:
            categories.append("complaint")
            confidences.append(0.88)
            evidence_tags.append("mixed_complaint_praise")
            continue

        # Prioritas 7: Saran kritis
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

        # Fallback seimbang (Karakteristik Komentar Olahraga & Kebugaran):
        if has_neg_sent:
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment_fallback")
        elif has_pos_sent and not has_critique_marker and not has_hope:
            categories.append("praise")
            confidences.append(0.75)
            evidence_tags.append("pos_sentiment_fallback")
        elif has_critique_marker:
            categories.append("complaint")
            confidences.append(0.74)
            evidence_tags.append("critique_marker_complaint")
        elif has_hope:
            categories.append("suggestion")
            confidences.append(0.72)
            evidence_tags.append("hope_fallback_sugg")
        elif is_sport_term and text_len >= 8:
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("sport_discussion_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_discourse_sugg")
        elif text_len >= 4:
            if has_sports_praise:
                categories.append("praise")
                confidences.append(0.65)
                evidence_tags.append("sports_appreciation_praise")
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
    print("SELESAI! ADVANCED CONTEXTUAL DATASET OLAHRAGA BERHASIL DIBUAT")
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
