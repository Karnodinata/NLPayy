"""
Kamus Leksikon & Normalisasi Slang Bahasa Indonesia Multi-Domain (NLPayy).
Mencakup kosakata percakapan media sosial YouTube Indonesia lintas 7 domain
(kebijakan pemerintah & politik, ekonomi, teknologi/gadget, gaming, olahraga, kuliner, hiburan).
Kategori Intensi:
1. complaint  : Keluhan, kritik, ketidakpuasan, protes, sindiran/sarkasme
2. praise     : Pujian, apresiasi, dukungan, rasa syukur, hiburan positif
3. question   : Pertanyaan informasi faktual, spesifikasi, jadwal, cara, lokasi, harga
4. suggestion : Saran perbaikan, usulan kebijakan, rekomendasi, permintaan topik/konten
"""

# ============================================================
# NORMALISASI KATA SLANG / SINGKATAN MEDIA SOSIAL INDONESIA
# ============================================================
SLANG_MAP = {
    # Negasi
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak",
    "tdk": "tidak", "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak",
    "enggak": "tidak", "engga": "tidak", "ora": "tidak", "tak": "tidak",
    "gasalah": "tidak salah", "gausa": "tidak usah", "gausah": "tidak usah",
    "gaada": "tidak ada", "gada": "tidak ada", "gabisa": "tidak bisa",
    "gamau": "tidak mau", "gajadi": "tidak jadi", "gajelas": "tidak jelas",
    "gaje": "tidak jelas", "nggk": "tidak", "gpp": "tidak apa apa",
    "kelaperan": "kelaparan", "kureng": "kurang", "zonk": "buruk",
    # Kata Hubung & Penunjuk
    "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah", "udah": "sudah",
    "blm": "belum", "lom": "belum", "belom": "belum", "bgt": "banget", "bngt": "banget", "bet": "banget",
    "bener": "benar", "bner": "benar", "beneran": "benar", "ril": "benar", "real": "benar",
    "dr": "dari", "dri": "dari", "utk": "untuk", "buat": "untuk", "aja": "saja", "ajah": "saja",
    "doang": "saja", "doank": "saja", "cuma": "hanya", "cuman": "hanya", "cm": "hanya", "cmn": "hanya",
    "tp": "tapi", "tpi": "tapi", "emang": "memang", "emg": "memang",
    "kl": "kalau", "klo": "kalau", "kalo": "kalau", "klau": "kalau",
    "sm": "sama", "sma": "sama", "krn": "karena", "karna": "karena",
    "trs": "terus", "trus": "terus", "skrg": "sekarang", "skg": "sekarang",
    "bkn": "bukan", "dlu": "dulu", "lg": "lagi", "lgi": "lagi",
    "jg": "juga", "jga": "juga", "pdhl": "padahal", "bsk": "besok", "kmrn": "kemarin",
    "bbrp": "beberapa", "samsek": "sama sekali", "lbh": "lebih", "byk": "banyak", "bnyk": "banyak",
    "kyk": "seperti", "kayak": "seperti", "kek": "seperti", "kaya": "seperti",
    # Kata Ganti & Sapaan
    "sy": "saya", "aku": "saya", "gue": "saya", "gw": "saya", "gua": "saya",
    "lu": "kamu", "elu": "kamu", "lo": "kamu", "loe": "kamu", "lw": "kamu", "ente": "kamu",
    "org": "orang", "orng": "orang", "bg": "bang", "bng": "bang",
    # Waktu & Ukuran
    "bln": "bulan", "thn": "tahun", "tgl": "tanggal", "jam": "jam",
    # Kata Tanya
    "knp": "kenapa", "knpa": "kenapa", "kenapah": "kenapa", "ngapa": "kenapa",
    "gmn": "gimana", "gmna": "gimana", "bgmn": "bagaimana", "mn": "mana",
    "kmn": "kemana", "dmn": "dimana", "dmana": "dimana", "sapa": "siapa",
    "kpn": "kapan", "kpnn": "kapan", "brp": "berapa", "berp": "berapa",
    # Modal & Permohonan
    "smg": "semoga", "moga": "semoga", "tlg": "tolong", "pls": "tolong", "plis": "tolong", "pliss": "tolong",
    "hrs": "harus", "bs": "bisa", "bisaa": "bisa", "jgn": "jangan",
    "mending": "lebih baik", "mendingan": "lebih baik", "coba": "coba", "cobain": "coba",
    # Apresiasi & Salam
    "makasi": "terima kasih", "makasih": "terima kasih", "mksh": "terima kasih", "trims": "terima kasih",
    "thx": "terima kasih", "tq": "terima kasih", "mantul": "mantap", "mantabb": "mantap", "mantav": "mantap",
    "top": "mantap", "kerenn": "keren", "josjis": "mantap", "jos": "mantap",
    # Multi-Domain Slang (Politik, Ekonomi, Gaming, Gadget, Kuliner, Olahraga)
    "gg": "keren", "ggwp": "keren banget", "ez": "mudah", "noob": "buruk", "nub": "buruk",
    "feeder": "beban", "troll": "merusak", "afk": "tidak aktif", "citer": "curang", "cheater": "curang",
    "dark system": "sistem curang", "batrenya": "baterai", "batere": "baterai", "hpnya": "ponsel",
    "lelet": "lambat", "lemot": "lambat", "ngelag": "macet", "lag": "macet",
    "fps drop": "patah patah", "throtling": "panas melambat", "overpriced": "kemahalan",
    "cawe2": "campur tangan", "cawe-cawe": "campur tangan", "omdo": "omong kosong",
    "mbg": "makan bergizi gratis", "podkes": "podcast",
    "recomended": "direkomendasikan", "recommended": "direkomendasikan",
    "pake": "pakai", "pk": "pakai", "pke": "pakai", "beli": "beli", "bli": "beli",
    "liat": "lihat", "dpt": "dapat", "dapet": "dapat", "tau": "tahu", "blg": "bilang",
}

# ============================================================
# KATA NEGASI & PENGUAT / PELEMAH (INTENSIFIERS)
# ============================================================
NEGATION_WORDS = {
    "tidak", "tak", "tiada", "bukan", "belum", "jangan", "gak", "ga",
    "ngga", "nggak", "tdk", "kaga", "kagak", "ndak", "enggak", "tanpa", "kurang",
}

BOOSTER_WORDS = {
    "sangat": 1.6, "amat": 1.5, "banget": 1.6, "bgt": 1.6, "benar": 1.4,
    "parah": 1.6, "terlalu": 1.6, "paling": 1.5, "sekali": 1.5, "sungguh": 1.5,
    "luar biasa": 1.8, "ekstrim": 1.7, "total": 1.6,
}

DIMINISHER_WORDS = {
    "agak": 0.65, "sedikit": 0.6, "dikit": 0.65, "lumayan": 0.8, "cukup": 0.8, "sekadar": 0.65,
}

CONTRAST_CONJUNCTIONS = {
    "tapi", "tetapi", "padahal", "sayangnya", "namun", "malah", "sedangkan", "melainkan", "justru",
}

# ============================================================
# 1. PRAISE LEXICON (Pujian, Apresiasi, Dukungan, Hiburan Positif)
# ============================================================
PRAISE_DICT = {
    # Apresiasi & Terima Kasih
    "terima kasih": 2.4, "terimakasih": 2.4, "makasih": 2.2, "thanks": 2.0, "thank you": 2.2,
    "matur nuwun": 2.2, "hatur nuhun": 2.2, "apresiasi": 2.4, "patut diapresiasi": 2.8,
    "hormat": 1.8, "salam hormat": 2.2, "selamat": 2.0,
    # Pujian Kualitas & Kekaguman Umum
    "mantap": 2.2, "mantap banget": 2.6, "keren": 2.3, "keren banget": 2.7, "hebat": 2.3,
    "terbaik": 2.6, "juara": 2.4, "bangga": 2.4, "membanggakan": 2.6, "bravo": 2.2,
    "salut": 2.4, "respect": 2.4, "respek": 2.3, "jempol": 2.0, "luar biasa": 2.6,
    "bagus": 2.1, "bagus banget": 2.6, "ciamik": 2.3, "paten": 2.2, "kece": 2.2,
    "gokil": 2.1, "menyala": 2.3, "menyala abangku": 2.7, "istimewa": 2.4, "sempurna": 2.6,
    "masterpiece": 2.8, "legend": 2.2, "epik": 2.2, "epic": 2.2, "jenius": 2.3,
    "cerdas": 2.2, "pintar": 2.0, "bijak": 2.2, "solutif": 2.4, "inovatif": 2.3,
    "profesional": 2.3, "responsif": 2.2, "efektif": 2.1, "efisien": 2.1, "tepat sasaran": 2.6,
    "sangat membantu": 2.6, "membantu masyarakat": 2.5, "ramah": 2.2, "bersih": 2.0, "nyaman": 2.2,
    "puas": 2.3, "memuaskan": 2.4, "memukau": 2.5,
    # Doa, Dukungan & Antusiasme YouTube
    "alhamdulillah": 2.4, "masyaallah": 2.4, "subhanallah": 2.1, "barakallah": 2.4,
    "berkah": 2.1, "berkah selalu": 2.6, "sehat selalu": 2.6, "sukses selalu": 2.6,
    "sukses terus": 2.6, "panjang umur": 2.4, "semangat terus": 2.5, "maju terus": 2.3,
    "tetap semangat": 2.4, "dukung": 2.1, "mendukung": 2.2, "solid": 2.1,
    "idola": 2.3, "panutan": 2.4, "favorit": 2.3, "suka banget": 2.6, "cinta banget": 2.5,
    "akhirnya upload": 2.5, "ditunggu tunggu": 2.3, "tidak pernah gagal": 2.7, "selalu seru": 2.5,
    # Multi-Domain (Konten, Podcast, Kuliner, Gadget, Gaming, Olahraga)
    "edukatif": 2.5, "bermanfaat": 2.4, "menginspirasi": 2.5, "inspiratif": 2.5,
    "daging semua": 2.6, "ilmu baru": 2.3, "penjelasan jelas": 2.5, "mudah dipahami": 2.4,
    "lucu banget": 2.5, "ngakak": 2.0, "ngakak parah": 2.4, "menghibur": 2.4, "seru": 2.1, "seru banget": 2.5,
    "asik": 2.0, "adem": 2.1, "terharu": 2.1, "merinding": 2.0,
    "enak": 2.1, "enak banget": 2.6, "lezat": 2.4, "gurih": 2.2, "nikmat": 2.3, "sedap": 2.3,
    "menggugah selera": 2.5, "bikin ngiler": 2.4, "nagih": 2.2, "murah meriah": 2.4,
    "direkomendasikan": 2.3, "worth it": 2.3, "value for money": 2.4, "awet": 2.1, "kencang": 2.0,
    "smooth": 2.1, "mulus": 2.0, "ganteng": 2.1, "cantik": 2.1, "cakep": 2.2,
    "setuju banget": 2.4, "setuju pak": 2.3,
}

# ============================================================
# 2. COMPLAINT LEXICON (Keluhan, Kritik, Protes, Kekecewaan, Makian)
# ============================================================
COMPLAINT_DICT = {
    # Politik, Kebijakan & Ekonomi Publik
    "korupsi": 2.9, "koruptor": 2.9, "suap": 2.7, "gratifikasi": 2.6, "nepotisme": 2.8,
    "oligarki": 2.7, "dinasti": 2.5, "rezim": 2.4, "zalim": 2.8, "otoriter": 2.7,
    "pencitraan": 2.7, "omong kosong": 2.8, "janji palsu": 2.9, "ingkar janji": 2.8,
    "bohong": 2.6, "pembohong": 2.8, "menipu": 2.7, "penipuan": 2.8, "manipulasi": 2.6,
    "penjilat": 2.8, "pendengung": 2.5, "campur tangan": 2.3, "mafia": 2.7, "calo": 2.7,
    "hukum tumpul": 2.9, "tidak adil": 2.7, "merugikan rakyat": 2.9, "menyengsarakan": 2.9,
    "beban rakyat": 2.8, "mencekik": 2.8, "pajak naik": 2.7, "harga naik": 2.6,
    "melambung": 2.6, "meroket": 2.5, "mahal": 2.3, "mahal banget": 2.8, "kemahalan": 2.7,
    "inflasi": 2.1, "pengangguran": 2.5, "nganggur": 2.5, "susah kerja": 2.6, "kena phk": 2.7,
    "kemiskinan": 2.4, "sengsara": 2.7, "menderita": 2.7, "tersiksa": 2.7, "kelaparan": 2.7,
    "anggaran bocor": 2.8, "gaji buta": 2.9, "tidur nyenyak": 2.3, "dagelan": 2.6, "sandiwara": 2.6,
    "morat marit": 2.8, "amburadul": 2.8, "bobrok": 2.8, "kacau": 2.5, "hancur": 2.6, "ancur": 2.6,
    # Kualitas Buruk, Kekecewaan & Frustrasi Umum
    "kecewa": 2.7, "mengecewakan": 2.8, "menyesal": 2.5, "nyesel": 2.5, "kapok": 2.6,
    "parah": 2.4, "parah banget": 2.8, "buruk": 2.4, "jelek": 2.4, "jelek banget": 2.7,
    "payah": 2.5, "sampah": 2.7, "rusak": 2.5, "rusak parah": 2.9, "cacat": 2.6,
    "gagal": 2.4, "tidak becus": 2.9, "tidak mampu": 2.5, "tidak jelas": 2.6, "ngawur": 2.7,
    "blunder": 2.6, "lambat": 2.3, "terlambat": 2.4, "telat": 2.1, "macet": 2.3,
    "error": 2.4, "crash": 2.5, "bug": 2.3, "ribet": 2.4, "susah": 2.1, "sulit": 2.0,
    "rugi": 2.4, "merugikan": 2.6, "buang waktu": 2.5, "buang duit": 2.6, "percuma": 2.5, "sia sia": 2.5,
    "aneh": 2.1, "bingung": 1.8, "pusing": 2.0, "capek": 2.1, "lelah": 1.9, "muak": 2.7,
    "bosan": 2.2, "malas": 2.0, "kesal": 2.5, "marah": 2.4, "jengkel": 2.5,
    "sedih": 2.1, "miris": 2.6, "kasihan": 2.2, "prihatin": 2.3, "memprihatinkan": 2.6,
    "takut": 2.0, "khawatir": 2.0, "meresahkan": 2.6, "memalukan": 2.7, "menjijikkan": 2.8,
    "lebay": 2.4, "norak": 2.4, "cringe": 2.4, "sok pintar": 2.6, "banyak gaya": 2.5,
    # Multi-Domain Keluhan (Gadget, Gaming, Kuliner, Olahraga, Konten)
    "overheat": 2.7, "panas": 1.9, "boros": 2.4, "baterai boros": 2.8, "kamera burik": 2.7,
    "burik": 2.5, "patah patah": 2.5, "sistem curang": 2.8, "curang": 2.6, "beban": 2.1,
    "lose streak": 2.5, "hambar": 2.5, "amis": 2.5, "asin banget": 2.3, "alot": 2.4,
    "kotor": 2.3, "jorok": 2.6, "bau": 2.2, "berisik": 2.2, "sempit": 2.0, "judes": 2.6, "arogan": 2.7,
    # Frasa Retoris Keluhan
    "kok malah": 2.6, "kok begini": 2.5, "kok begitu": 2.5, "kok gini": 2.5, "kok gitu": 2.5,
    "kok belum": 2.3, "kok lama": 2.5, "kok tidak": 2.3, "sampai kapan": 2.5, "apa gunanya": 2.7,
    # Makian & Umpatan
    "tolol": 2.9, "goblok": 2.9, "bego": 2.7, "dungu": 2.8, "bodoh": 2.6, "idiot": 2.7,
    "anjing": 2.8, "bangsat": 2.9, "brengsek": 2.7, "bajingan": 2.9, "bacot": 2.7,
}

# ============================================================
# 3. QUESTION LEXICON (Pertanyaan Informasi Faktual & Klarifikasi)
# ============================================================
QUESTION_DICT = {
    # Kata Tanya Eksplisit
    "apakah": 2.4, "kapankah": 2.5, "dimanakah": 2.5, "kemanakah": 2.4, "darimanakah": 2.4,
    "siapakah": 2.4, "berapakah": 2.5, "bagaimanakah": 2.5, "manakah": 2.3,
    "bolehkah": 2.5, "bisakah": 2.5, "adakah": 2.4, "benarkah": 2.3, "mungkinkah": 2.3,
    "kapan": 2.1, "dimana": 2.2, "di mana": 2.2, "kemana": 2.0, "darimana": 2.0,
    "berapa": 2.3, "berapaan": 2.4, "siapa": 1.9, "gimana cara": 2.7, "bagaimana cara": 2.7,
    "gimana caranya": 2.8, "bagaimana caranya": 2.8,
    # Pola Bertanya Percakapan YouTube
    "mau tanya": 2.9, "mau nanya": 2.9, "numpang tanya": 2.9, "numpang nanya": 2.9,
    "izin bertanya": 2.9, "izin tanya": 2.8, "nanya dong": 2.8, "tanya dong": 2.8,
    "ada yang tahu": 2.8, "ada yang tau": 2.8, "ada yang paham": 2.6,
    "bisa tidak": 2.4, "boleh tidak": 2.4, "ada tidak": 2.3, "aman tidak": 2.5,
    "cocok tidak": 2.5, "berlaku tidak": 2.5, "ready tidak": 2.4,
    "beli dimana": 2.8, "beli di mana": 2.8, "lokasi dimana": 2.8, "alamat dimana": 2.8,
    "nonton dimana": 2.8, "tayang dimana": 2.8, "daftar dimana": 2.7, "cara daftar": 2.7,
    "harganya berapa": 2.8, "harga berapa": 2.8, "jam berapa": 2.7, "tanggal berapa": 2.7,
    "kapan mulai": 2.7, "kapan berlaku": 2.8, "kapan rilis": 2.8, "kapan tayang": 2.8,
    "kapan upload": 2.7, "kapan buka": 2.7, "kapan dibuka": 2.7, "kapan cair": 2.7,
    "judulnya apa": 2.8, "judul lagunya": 2.8, "lagu apa": 2.6, "film apa": 2.6,
    "resepnya apa": 2.7, "bumbunya apa": 2.7, "speknya apa": 2.7, "pakai apa": 2.4,
    "bedanya apa": 2.7, "apa bedanya": 2.7, "artinya apa": 2.7, "apa artinya": 2.7,
    "info dong": 2.5, "spill harga": 2.6, "spill link": 2.6, "spill lokasi": 2.6,
}

# ============================================================
# 4. SUGGESTION LEXICON (Saran, Usulan Kebijakan, Request Konten)
# ============================================================
SUGGESTION_DICT = {
    # Penanda Saran & Rekomendasi Eksplisit
    "saran": 2.5, "saran saya": 2.9, "saranku": 2.8, "usul": 2.5, "usulan": 2.6, "usul saya": 2.9,
    "masukan": 2.5, "rekomendasi": 2.4, "solusi": 2.2, "solusinya": 2.4, "alternatif": 2.1,
    "sebaiknya": 2.9, "seharusnya": 2.6, "harusnya": 2.4, "semestinya": 2.6, "mestinya": 2.5,
    "alangkah baiknya": 2.9, "ada baiknya": 2.8, "lebih baik": 2.6, "hendaknya": 2.7, "idealnya": 2.4,
    # Permohonan Perbaikan & Tindakan Kebijakan
    "tolong": 2.3, "mohon": 2.4, "harap": 2.2, "diharapkan": 2.3, "usahakan": 2.3,
    "evaluasi": 2.6, "dievaluasi": 2.6, "perbaiki": 2.7, "diperbaiki": 2.6,
    "benahi": 2.7, "dibenahi": 2.6, "tingkatkan": 2.5, "ditingkatkan": 2.4,
    "tinjau ulang": 2.8, "kaji ulang": 2.8, "revisi": 2.5, "audit": 2.5,
    "usut tuntas": 2.8, "tindak tegas": 2.8, "tegakkan hukum": 2.7, "tertibkan": 2.6,
    "turunkan harga": 2.7, "turunkan pajak": 2.8, "utamakan": 2.5, "prioritaskan": 2.6,
    "fokus pada": 2.3, "perhatikan": 2.3, "kawal": 2.2, "jangan lupa": 2.5, "jangan sampai": 2.3,
    "ke depannya": 2.5, "kedepannya": 2.5, "ke depan": 2.2, "kalau bisa": 2.5,
    "mari kita": 2.5, "ayo kita": 2.5, "yuk kita": 2.5,
    # Permintaan Konten / Kolaborasi / Review di YouTube
    "undang": 2.7, "tolong undang": 3.0, "coba undang": 2.9, "undang lagi": 2.8,
    "ajak": 2.4, "ajakin": 2.6, "coba ajak": 2.8,
    "coba bahas": 2.9, "tolong bahas": 2.9, "bahas dong": 2.9, "bahas lagi": 2.7, "next bahas": 3.0,
    "coba review": 2.9, "review dong": 2.9, "next review": 2.9,
    "coba mampir": 2.8, "cobain": 2.6, "coba main": 2.7, "mainin": 2.5,
    "bikin konten": 2.7, "bikin part": 2.7, "lanjut part": 2.7, "bikinin": 2.7, "buatkan": 2.7,
    "ditunggu kolab": 2.7, "collab sama": 2.7, "kolaborasi sama": 2.7,
}

# ============================================================
# POLA SARKASME / INCONGRUITY (Ketidaksesuaian Semantik)
# ============================================================
SARCASM_TRIGGER_WORDS = {
    "keren", "mantap", "hebat", "terima kasih", "makasih", "apresiasi",
    "salut", "respect", "luar biasa", "top", "juara", "gokil", "bangga", "terbaik",
}

NEG_SITUATION_WORDS = {
    "terlambat", "mogok", "macet", "panas", "rusak", "error", "server down",
    "calo", "judes", "mahal", "kemahalan", "batal", "bau", "melonjak", "melambung",
    "meroket", "mati lampu", "padam", "hancur", "ancur", "bobrok", "kacau",
    "sistem curang", "lose streak", "overheat", "baterai boros", "korupsi", "koruptor",
    "pajak naik", "harga naik", "susah kerja", "nganggur", "kelaparan", "puasa tiap hari",
    "sengsara", "menderita", "miskin", "banjir", "antrean", "antri",
}
