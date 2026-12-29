import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_popculture_entertainment_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_popculture_entertainment_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_popculture_entertainment_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN POP CULTURE & ENTERTAINMENT")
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
    # PATTERNS DOMAIN POP CULTURE, ENTERTAINMENT, FILM & PODCAST
    # -----------------------------------------------------------

    # A. SARKASME & SATIRE POP CULTURE -> COMPLAINT
    POPCULTURE_SARCASM = re.compile(
        r"\b("
        r"akting kayu|plot armor setebal baja|animasi powerpoint|animasi slide|cringe parah|"
        r"humor bapak bapak|jokes bapak bapak|settingan parah|keliatan settingan|terlalu dibuat buat|"
        r"iklan marjan multiverse|maksa banget lucunya|maksa banget komedinya|garing abis|"
        r"garing parah|overrated parah|film ampas|tontonan ampas|buang buang waktu"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(bagus|keren|lucu|rame|viral|hebat|masterpiece|seru|menarik)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(garing|cringe|kecewa|jelek|zonk|hancur|rusak|maksa|kaku|ngebosenin|bosen|lebay|settingan)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK ALUR, KONTEN, AKTING & PRODUKSI (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        # Kritik alur & cerita
        r"plot hole|plot hole parah|endingnya jelek|ending jelek|ending gantung|ending ampas|"
        r"alur lambat|alur membosankan|ngebosenin|bosenin|gak masuk akal|ga masuk akal|"
        r"kecewa sama ending|kecewa banget|merusak cerita|rusak ceritanya|melenceng dari manga|"
        # Kritik akting & teknis produksi
        r"akting kaku|akting jelek|akting buruk|cgi jelek|cgi ampas|visual buram|sound jelek|"
        r"audio kresek|sound mixing hancur|suaranya kekecilan|audio gak jelas|audionya parah|"
        # Kritik konten & impresi negatif
        r"garing|cringe|lebay|lebay banget|settingan|terlalu dibuat buat|dibuat buat|"
        r"gak lucu|ga lucu|garing banget|clickbait|buang waktu|menyesal nonton|bikin emosi"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "kecewa", "jelek", "garing", "cringe", "lebay", "kaku", "rusak", "hancur", "bosen",
        "bosan", "parah", "maksa", "settingan", "zonk", "menyesal", "rugi", "lemah", "kacau"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN / REKOMENDASI & REQUEST BINTANG TAMU/KONTEN (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        # Request bintang tamu & kolaborasi
        r"undang lagi|undang dong|tolong undang|ajak lagi|collab lagi|collab sama|"
        r"bikin part 2|part 2 dong|lanjut part 2|next undang|coba undang|undang halda|"
        r"undang dokter tirta|undang aloy|undang niko|colab sama|bikin series|"
        # Saran konten & rekomendasi tontonan
        r"mending nonton|sebaiknya tonton|seharusnya endingnya|harusnya gini|saran saya|"
        r"saran gua|rekomendasi film|rekomendasi anime|coba bahas|bahas dong|bedah film|"
        r"bahas ending|tonton versi|mending baca manganya|baca manga|next bahas"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN ALUR, LAGU & DETAIL KONTEN (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|gimana|bagaimana|adakah|knp|bgmn|"
        r"judul lagunya apa|judul lagu menit|menit ke berapa|lagu siapa|siapa nama ceweknya|"
        r"siapa nama pemeran|kapan rilis|kapan tayang|kapan season|ada di netflix gak|"
        r"maksud endingnya apa|artinya apa|kenapa eren|apa hubungannya)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|siapa|gimana|bagaimana|judul lagu|menit ke|kapan tayang)\b",
        re.IGNORECASE
    )

    # E. PUJIAN HUMOR, SINEMATOGRAFI & KARYA (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Pujian komedi & podcast
        r"ngakak abis|ngakak parah|ngakak banget|ketawa terus|ketawa sampe nangis|"
        r"ketawa sampe sakit perut|lucu banget|lucu parah|pecah banget|pecah parah|"
        r"jokes berbobot|chemistry nya dapet|chemistry dapet|menghibur banget|menghibur parah|"
        r"video ini isinya vitamin|isinya vitamin|mood booster|bikin mood naik|"
        # Pujian kreator & sinematografi (Agung Hapsah, Radit, Ngelantur)
        r"agung hapsah|bang radit|raditya dika|fikri ngelantur|ngelantur indonesia|malaka books|"
        r"masterpiece|karya luar biasa|sinematografi kelas dewa|visual memanjakan mata|"
        r"editing kelas dunia|narasi berbobot|analisis mendalam|nostalgia masa kecil|"
        r"kartun terbaik|animasi terbaik|merinding nontonnya|soundtrack juara|ost terbaik|"
        r"keren banget|respect banget|salut banget|terima kasih hiburannya|makasih bang"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"ngakak|lucu|pecah|gokil|edan|keren|mantap|mantul|juara|the best|masterpiece|"
        r"terbaik|salut|respect|suka banget|love it|seru|menghibur|legend|nostalgia"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "ngakak", "lucu", "keren", "mantap", "gokil", "seru", "pecah", "menghibur", "suka",
        "senang", "terbantu", "makasih", "hebat", "terbaik", "puas", "nikmat", "nostalgia"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Pop Culture)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme pop culture -> COMPLAINT
        sarcasm_match = POPCULTURE_SARCASM.search(clean)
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
        has_request = bool(re.search(r"\b(undang|collab|part 2|dong bang|bang coba|next bahas|bahas dong|plis|please)\b", clean))
        has_laugh = bool(re.search(r"\b(wkwk|wkwkwk|haha|hahaha|ngakak|awok|lucu|pecah|gokil)\b", clean))
        is_pop_term = bool(re.search(r"\b(film|anime|kartun|lagu|musik|podcast|episode|karakter|cerita|ending|alur|series|iklan|marjan|aot|eren)\b", clean))
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan lagu / alur / rilis
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_popculture")
            continue

        # Prioritas 3: Pujian eksplisit karya / humor / kreator
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_pop:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan alur / akting / teknis eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_pop:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran bintang tamu / konten / rekomendasi eksplisit
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_pop:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed celaan + pujian -> COMPLAINT (misal: visual keren tapi alur garing)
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
        if quick_praise and not comp_match and not has_neg_sent and not sugg_match and not has_critique_marker and not has_hope and not has_request:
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

        has_entertain_praise = bool(re.search(r"\b(vitamin|rame|ramee|asik|asyik|menghibur|favorit|candu|gemes|lucu|pecah|seru|keren|gokil|juara|terbaik|mantap|mantul|ngakak|kocak|nagih)\b", clean))

        # Fallback seimbang (Karakteristik Komentar Pop Culture & Entertainment):
        if has_neg_sent:
            categories.append("complaint")
            confidences.append(0.78)
            evidence_tags.append("neg_sentiment_fallback")
        elif has_pos_sent and not has_critique_marker and not has_hope and not has_request:
            categories.append("praise")
            confidences.append(0.75)
            evidence_tags.append("pos_sentiment_fallback")
        elif has_critique_marker:
            categories.append("complaint")
            confidences.append(0.74)
            evidence_tags.append("critique_marker_complaint")
        elif has_hope or has_request:
            categories.append("suggestion")
            confidences.append(0.72)
            evidence_tags.append("request_hope_fallback_sugg")
        elif is_pop_term and text_len >= 8:
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("pop_discussion_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_discourse_sugg")
        elif text_len >= 4:
            if has_laugh or has_entertain_praise:
                categories.append("praise")
                confidences.append(0.65)
                evidence_tags.append("laugh_entertain_praise")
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
    print("SELESAI! ADVANCED CONTEXTUAL DATASET POP CULTURE BERHASIL DIBUAT")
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
