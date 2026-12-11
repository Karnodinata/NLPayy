import re
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

input_raw = ROOT / "Dataset" / "dataset_gaming_esports_raw.csv"
output_labeled = ROOT / "Dataset" / "dataset_gaming_esports_labeled.csv"
output_clean = ROOT / "Dataset" / "dataset_gaming_esports_clean.csv"

def run_labeling():
    print("=" * 65)
    print("ADVANCED CONTEXTUAL LABELING - DOMAIN GAMING & ESPORTS")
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
    # PATTERNS DOMAIN GAMING, ESPORTS, MLBB & STREAMER
    # -----------------------------------------------------------

    # A. SARKASME GAMER & KOMUNITAS -> COMPLAINT
    GAMING_SARCASM = re.compile(
        r"\b("
        r"dark system|skill isu|skill issue|turu|epic abadi|beban keluarga|beban tim|"
        r"makasih monton|makasih moonton|bintangku hilang|montod|bocil kematian|bocil epik|"
        r"mekanik purba|otak purba|troll pick|jagoan lobi|badak berkeliaran|stuck di epic|"
        r"bintang hilang|bintang melayang|retri indomaret|retri bapuk|salam hangat monton|"
        r"player tier badak|buta map permanen|jago kandang"
        r")\b",
        re.IGNORECASE
    )

    def is_structural_sarcasm(clean: str) -> bool:
        praise_words = r"(jago|hebat|pro|gg|keren|mantap|meta|sakti|op|winrate)"
        negation_bridge = r"(tapi|padahal|sayangnya|cuman|cuma|hanya saja|namun|malah|justru)"
        neg_words = r"(beban|feeder|troll|afk|noob|nub|bapuk|blunder|kalah|losestreak|nerf|sampah|buta map|epic)"
        pattern = re.compile(
            praise_words + r".{0,30}" + negation_bridge + r".{0,30}" + neg_words,
            re.IGNORECASE
        )
        return bool(pattern.search(clean))

    # B. KELUHAN / KRITIK GAMEPLAY, META & ESPORTS (COMPLAINT)
    COMPLAINT_PATTERN = re.compile(
        r"\b("
        # Keluhan gameplay & rank
        r"losestreak|lose streak|feeder|feeding|afk|troll|troller|buta map|publik tolol|"
        r"bocil|beban|beban tim|dark system|stuck epic|susah naik mythic|susah naik rank|"
        r"retri ampas|retri miss|delay skill|ping merah|lag parah|patah patah|fps drop|"
        r"cheater|cheat|maphack|script|cheat radar|hadeh|capek|aduh|astaga|yahh|elah|"
        # Keluhan balance hero & game
        r"nerf parah|hero ampas|hero sampah|gak balance|ga balance|terlalu op|ga ngotak|"
        r"rusak gameplay|bikin males main|boros mana|gampang diculik|darah tipis|"
        r"bosan|bosen|heronya itu itu aja|itu itu aja|aneh|aneh banget|gak masuk akal|"
        r"maksa|maksa banget|makin jelek|makin ampas|kacau|cringe|joty|joke of the year|"
        # Keluhan esports / tim
        r"blunder|throw game|kecolongan lord|kena comeback|kebantai|rata|bapuk|rotasi lambat|"
        r"drafting jelek|draft ampas|coach bapuk|kecewa mainnya|main konyol|hancur gamenya|"
        r"dilepas mulu|lepas mulu|kalah mulu|bapuk bener"
        r")\b",
        re.IGNORECASE
    )

    NEG_SENTIMENT_WORDS = [
        "kalah", "beban", "feeder", "troll", "afk", "bapuk", "blunder", "kecewa", "kesal",
        "parah", "jelek", "rusak", "cacat", "ampas", "sampah", "hancur", "emosi", "stres",
        "susah", "berat", "gagal", "lemah", "lemot", "rugi", "turu", "bosan", "bosen", "aneh",
        "cringe", "kacau", "males", "capek", "muak"
    ]
    NEG_SENTIMENT_PATTERN = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in NEG_SENTIMENT_WORDS) + r")\b",
        re.IGNORECASE
    )

    # C. SARAN BUILD, META & REQUEST GAME/HERO (SUGGESTION)
    SUGGESTION_EXPLICIT = re.compile(
        r"\b("
        # Saran gameplay & build
        r"mending|mendingan|lebih baik|sebaiknya|seharusnya|harusnya|harusny|saran saya|saran gua|"
        r"rekomendasi|rekomendasikan|build nya|item nya|pake item|beli item|ganti item|"
        r"counter pake|counter nya|bawa spell|pake flicker|pake purify|rotasi ke|"
        r"fokus objektif|fokus turret|jangan mukill|tahan lord|tunggu late game|"
        r"ban hero|pick hero|mending pick|prioritas pick|patut ditunggu|patut dicoba|"
        # Harapan & usulan netizen
        r"semoga|moga|ngarep|ngarepnya|harapan saya|harapan gua|berharap|plis|please|"
        r"coba baca|coba cek|coba liat|jangan lupa|perlu|wajib|"
        # Request konten streamer / gameplay
        r"bang windah main|bang miawaug main|bang tepsi bahas|bang heroisgod bahas|"
        r"next main|coba main|cobain game|main game|request game|request hero|"
        r"coba gameplay|bikin video|bahas counter|tutorial combo|tips lolos epic"
        r")\b",
        re.IGNORECASE
    )

    # D. PERTANYAAN META, BUILD & JADWAL (QUESTION)
    QUESTION_PATTERN = re.compile(
        r"(\?|"
        r"\b(apakah|kenapa|mengapa|kapan|siapa|gimana|bagaimana|adakah|knp|bgmn|"
        r"mending mana|bagusan mana|pilih mana|worth it gak|worth it ga|beneran bisa|"
        r"item apa|emblem apa|counter nya apa|bisa solo rank gak|kapan rilis|kapan live|"
        r"kapan main lagi|hero apa|combo apa|efeknya apa|cara mainnya gimana)\b"
        r")",
        re.IGNORECASE
    )
    QUESTION_WORD = re.compile(
        r"\b(kenapa|mengapa|apakah|kapan|siapa|gimana|bagaimana|mending mana|item apa|emblem apa|counter apa|bisa solo)\b",
        re.IGNORECASE
    )

    # E. PUJIAN STREAMER, GAMEPLAY & TIM (PRAISE)
    PRAISE_PATTERN = re.compile(
        r"\b("
        # Apresiasi streamer & kreator
        r"bang windah|windah basudara|bang reggie|miawaug|bang tepsi|tepsimoba|heroisgod|"
        r"streamer panutan|bapak streamer|konten menghibur|lucu banget|bikin ngakak|"
        r"ngakak parah|seru banget|menghibur parah|terima kasih hiburannya|makasih bang windah|"
        r"makasih bang reggie|makasih bang tepsi|edukatif banget gameplaynya|"
        # Apresiasi skill / gameplay
        r"fast hand|mekanik dewa|mekanik tinggi|montage keren|retri on point|retri dewa|"
        r"jago banget|pro player|clutch banget|comeback manis|on point|gameplay gila|"
        r"gg|ggwp|ez game|nice try|nt|keren parah|respect|salut banget|gokil"
        r")\b",
        re.IGNORECASE
    )

    QUICK_PRAISE_PATTERN = re.compile(
        r"\b("
        r"gg|ggwp|keren|mantap|mantul|top|juara|gokil|edan|gahar|seru|ngakak|lucu|"
        r"jago|pro|the best|bagus|menarik|suka banget|love it|sukses terus|respect"
        r")\b",
        re.IGNORECASE
    )

    POS_SENTIMENT_WORDS = [
        "bagus", "keren", "mantap", "gokil", "jago", "pro", "seru", "lucu", "ngakak",
        "menghibur", "senang", "terbantu", "makasih", "terima kasih", "hebat", "terbaik", "puas"
    ]

    print("\n[+] Menjalankan contextual classification engine (Domain: Gaming & Esports)...", flush=True)

    categories = []
    confidences = []
    evidence_tags = []

    for idx, row in df.iterrows():
        raw = str(row["raw_text"])
        clean = str(row["komentar_bersih"]).lower()

        # Prioritas 1: Sarkasme gamer -> COMPLAINT
        sarcasm_match = GAMING_SARCASM.search(clean)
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
        is_gaming_term = bool(re.search(r"\b(hero|build|item|rank|mythic|epic|lord|turtle|turret|lane|mid|gold|exp|roam|jungler|retri|spell|emblem|patch|game|gta|cod|roblox|mlbb|efootball|fifa)\b", clean))
        text_len = len(clean.split())

        # Prioritas 2: Pertanyaan meta / hero / game
        if (is_question and (has_q_word or "?" in raw)) and not (praise_match and not comp_match):
            categories.append("question")
            confidences.append(0.94 if has_q_word else 0.88)
            evidence_tags.append("question_gaming")
            continue

        # Prioritas 3: Pujian eksplisit streamer / pro gameplay
        if praise_match and not comp_match and not sugg_match:
            categories.append("praise")
            confidences.append(0.95)
            evidence_tags.append(f"praise_gaming:{praise_match.group(0)[:40]}")
            continue

        # Prioritas 4: Keluhan / kritik gameplay & tim eksplisit
        if comp_match and not sugg_match and not praise_match:
            categories.append("complaint")
            confidences.append(0.95)
            evidence_tags.append(f"complaint_gaming:{comp_match.group(0)[:40]}")
            continue

        # Prioritas 5: Saran build, tips & request game eksplisit
        if sugg_match and not comp_match:
            categories.append("suggestion")
            confidences.append(0.92)
            evidence_tags.append(f"sugg_gaming:{sugg_match.group(0)[:40]}")
            continue

        # Prioritas 6: Mixed kritik + pujian -> COMPLAINT (misal: gameplay jago tapi rotasi telat)
        if comp_match and praise_match:
            categories.append("complaint")
            confidences.append(0.88)
            evidence_tags.append("mixed_complaint_praise")
            continue

        # Prioritas 7: Saran kritis (saran + keluhan ke tim/game)
        if sugg_match and comp_match:
            categories.append("suggestion")
            confidences.append(0.86)
            evidence_tags.append("sugg_critical")
            continue

    # Prioritas 8: Quick praise (hanya jika tanpa kontras, tanpa keluhan, dan tanpa kata saran/harapan)
        has_hope = bool(re.search(r"\b(semoga|moga|harusny|harusnya|mending|coba)\b", clean))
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

        # Fallback seimbang (Karakteristik Komentar Gaming / Streamer):
        has_laughter = bool(re.search(r"\b(wkwk|wkwkwk|haha|hahaha|ngakak|awok|awkwk|xixi|anjir|anjayy)\b", clean))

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
        elif is_gaming_term and text_len >= 6:
            categories.append("suggestion")
            confidences.append(0.70)
            evidence_tags.append("gaming_discussion_sugg")
        elif text_len >= 10:
            categories.append("suggestion")
            confidences.append(0.68)
            evidence_tags.append("long_discourse_sugg")
        elif text_len >= 4:
            if has_laughter:
                categories.append("praise")
                confidences.append(0.65)
                evidence_tags.append("laughter_praise")
            else:
                # Komentar pendek tanpa emosi khusus di video gaming sering opini/keluhan
                categories.append("complaint")
                confidences.append(0.60)
                evidence_tags.append("medium_discourse_complaint")
        else:
            if has_laughter:
                categories.append("praise")
                confidences.append(0.60)
                evidence_tags.append("short_laugh_praise")
            else:
                categories.append("praise")
                confidences.append(0.55)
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
    print("SELESAI! ADVANCED CONTEXTUAL DATASET GAMING BERHASIL DIBUAT")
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

