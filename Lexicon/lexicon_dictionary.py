"""
Lexicon Dictionary for Indonesian Social Media Sentiment & Intent Classification.
Domain: Transportasi Publik (PT Kereta Api Indonesia / KAI & Transportasi Umum).
Categories:
1. complaint  : Keluhan, kritik, keresahan, protes, kata makian, gangguan layanan, keterlambatan
2. praise     : Pujian, apresiasi, kepuasan penumpang, doa, kebanggaan
3. question   : Pertanyaan informasi tiket, jadwal, rute, aturan, tarif, ketersediaan
4. suggestion : Saran, usulan rute/gerbong baru, rekomendasi fasilitas, perbaikan layanan
"""

# ============================================================
# NORMALISASI KATA SLANG / SINGKATAN BAHASA INDONESIA & TRANSPORTASI
# ============================================================
SLANG_MAP = {
    # Negasi
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak",
    "tdk": "tidak", "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak",
    "enggak": "tidak", "engga": "tidak", "gasalah": "tidak salah", "gausa": "tidak usah",
    "gaada": "tidak ada", "gabisa": "tidak bisa", "gamau": "tidak mau", "kelaperan": "kelaparan",
    "gada": "tidak ada", "gajadi": "tidak jadi", "nggk": "tidak", "gpp": "tidak apa apa",
    # Kata Hubung & Penunjuk
    "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah", "udah": "sudah",
    "blm": "belum", "lom": "belum", "bgt": "banget", "bener": "benar", "beneran": "benar",
    "dr": "dari", "utk": "untuk", "buat": "untuk", "aja": "saja", "tp": "tapi", "tpi": "tapi",
    "emang": "memang", "kl": "kalau", "klo": "kalau", "klau": "kalau", "sm": "sama", "sma": "sama",
    "krn": "karena", "karna": "karena", "trs": "terus", "trus": "terus", "skrg": "sekarang",
    "bkn": "bukan", "dlu": "dulu", "lg": "lagi", "jg": "juga", "jga": "juga", "pdhl": "padahal",
    "bsk": "besok", "kmrn": "kemarin", "bbrp": "beberapa", "samsek": "sama sekali",
    # Kata Ganti
    "sy": "saya", "aku": "saya", "gue": "saya", "gw": "saya", "gua": "saya",
    "lu": "kamu", "elu": "kamu", "lo": "kamu", "lw": "kamu", "ente": "kamu",
    # Domain Transportasi & KAI
    "kreta": "kereta", "ka": "kereta api", "krl": "commuter line", "kai": "kereta api indonesia",
    "tiker": "tiket", "tkt": "tiket", "acses": "access", "acsess": "access", "akses": "access",
    "app": "aplikasi", "st": "stasiun", "stsn": "stasiun", "grbg": "gerbong",
    "eko": "ekonomi", "ekso": "eksekutif", "bisnis": "bisnis", "prami": "pramugari", "prama": "pramugara",
    "nataru": "natal dan tahun baru", "lebaran": "lebaran", "mudik": "mudik", "loket": "loket",
    "psn": "pesan", "pesen": "pesan", "booking": "pesan", "resched": "reschedule",
    "cancle": "batal", "cancel": "batal", "rfnd": "refund",
    # Waktu, Tanggal & Bulan
    "bln": "bulan", "thn": "tahun", "tgl": "tanggal", "des": "desember", "december": "desember",
    "nov": "november", "okt": "oktober", "jan": "januari", "feb": "februari",
    # Kata Tanya
    "knp": "kenapa", "knpa": "kenapa", "kenapah": "kenapa", "ngapa": "kenapa",
    "gmn": "gimana", "gmna": "gimana", "bgmn": "bagaimana", "mn": "mana",
    "kmn": "kemana", "dmn": "dimana", "sapa": "siapa", "kpn": "kapan", "kpnn": "kapan",
    "brp": "berapa", "berp": "berapa",
    # Modal & Permohonan
    "smg": "semoga", "moga": "semoga", "tlg": "tolong", "pls": "tolong", "plis": "tolong",
    "hrs": "harus", "bs": "bisa", "bisaa": "bisa", "jgn": "jangan",
    "mending": "lebih baik", "mendingan": "lebih baik",
    # Apresiasi & Salam
    "makasi": "terima kasih", "makasih": "terima kasih", "mksh": "terima kasih",
    "thx": "terima kasih", "tq": "terima kasih", "mantul": "mantap", "mantabb": "mantap",
    "top": "mantap", "kerenn": "keren", "josjis": "mantap", "jos": "mantap",
    # Gaming & Esports Slang
    "gg": "keren", "ggwp": "keren banget", "ez": "mudah", "noob": "buruk", "nub": "buruk",
    "bocil": "anak kecil", "feeder": "beban", "troll": "merusak", "afk": "tidak aktif",
    "citer": "curang", "cheater": "curang", "dark system": "sistem curang",
    # Gadget & Teknologi Slang
    "batrenya": "baterai", "batere": "baterai", "hpnya": "ponsel", "lelet": "lambat",
    "ngelag": "macet", "lag": "macet", "fps drop": "patah patah", "throtling": "panas melambat",
    # Politik & Isu Publik
    "cawe2": "campur tangan", "cawe-cawe": "campur tangan", "buzzer": "pendengung",
    "mbg": "makan bergizi gratis",
    # Olahraga, Film, Kuliner
    "fomo": "ikut ikutan", "joki": "pengganti", "pb": "rekor pribadi",
    "podkes": "podcast", "recomended": "direkomendasikan", "recommended": "direkomendasikan"
}

# ============================================================
# KATA NEGASI & PENGUAT / PELEMAH (INTENSIFIERS)
# ============================================================
NEGATION_WORDS = {
    "tidak", "tak", "tiada", "bukan", "belum", "jangan", "gak", "ga",
    "ngga", "nggak", "tdk", "kaga", "kagak", "ndak", "enggak", "tanpa", "kurang"
}

BOOSTER_WORDS = {
    "sangat": 1.8, "amat": 1.7, "banget": 1.8, "bgt": 1.7, "beneran": 1.5,
    "parah": 1.8, "terlalu": 1.7, "paling": 1.6, "sekali": 1.5, "sungguh": 1.6,
    "luar biasa": 2.0, "ekstrim": 1.9, "total": 1.8, "bener-bener": 1.8
}

DIMINISHER_WORDS = {
    "agak": 0.6, "sedikit": 0.5, "dikit": 0.6, "kurang": 0.6,
    "lumayan": 0.7, "cukup": 0.7, "sekadar": 0.6, "cuma": 0.7
}

CONTRAST_CONJUNCTIONS = {
    "tapi", "tetapi", "padahal", "sayangnya", "namun", "malah", "sedangkan", "melainkan"
}

# ============================================================
# 1. PRAISE LEXICON (Bobot Skor +1 sampai +3)
# ============================================================
PRAISE_DICT = {
    # Ucapan & Salam Hormat
    "selamat": 2.0, "terima kasih": 2.2, "terimakasih": 2.2, "makasih": 2.0,
    "thanks": 1.8, "thx": 1.6, "matur nuwun": 2.0, "matur suwun": 2.0,
    "apresiasi": 2.0, "salam hormat": 2.0, "hatur nuhun": 2.0,
    # Kata Sifat Pujian Kuat
    "mantap": 2.0, "mantap betul": 2.5, "mantul": 2.0, "keren": 2.0, "hebat": 2.2,
    "terbaik": 2.5, "juara": 2.2, "bangga": 2.2, "bravo": 2.0, "salut": 2.2,
    "respect": 2.2, "respek": 2.0, "jempol": 1.8, "jempolan": 2.0, "top": 2.0,
    "topmarkotop": 2.5, "jos": 1.8, "jospar": 2.0, "gokil": 1.8, "ciamik": 2.0,
    "ajib": 1.8, "paten": 2.0, "super": 1.8, "kece": 2.0, "aesthetic": 2.0, "estetik": 2.0,
    # Domain KAI & Layanan Kereta Api
    "nyaman": 2.2, "sangat nyaman": 2.5, "bersih": 2.0, "bersih banget": 2.5,
    "wangi": 2.0, "tepat waktu": 2.5, "on time": 2.5, "ramah": 2.0, "ramah banget": 2.5,
    "pelayanan ramah": 2.5, "petugas ramah": 2.5, "masinis ramah": 2.2, "prami ramah": 2.2,
    "mewah": 2.2, "suite class": 2.2, "panoramic": 2.0, "compartment": 2.2,
    "luxury": 2.0, "eksekutif mantap": 2.2, "ac dingin": 2.0, "kursi empuk": 2.2,
    "makanan enak": 2.0, "kuliner kereta": 1.8, "stasiun megah": 2.0, "stasiun bersih": 2.2,
    "toilet bersih": 2.5, "aman": 2.0, "tertib": 2.0, "rapi": 2.0,
    "favorit": 2.0, "transportasi andalan": 2.5, "kereta andalan": 2.5, "cinta kai": 2.5,
    "suka naik kereta": 2.2, "pengalaman menyenangkan": 2.5, "puas": 2.2,
    # Spiritual / Doa Baik
    "alhamdulillah": 2.2, "masyaallah": 2.2, "subhanallah": 2.0, "berkah": 2.0,
    "barakallah": 2.2, "berkah selalu": 2.5, "sehat selalu": 2.0, "panjang umur": 2.0,
    # Keberhasilan & Profesionalisme
    "luar biasa": 2.5, "menyala": 2.0, "menyala abangku": 2.5, "jenius": 2.2,
    "bagus": 1.8, "bagus banget": 2.2, "sukses": 2.0, "sukses selalu": 2.5, "menyenangkan": 1.8,
    "solutif": 2.2, "inovatif": 2.2, "cerdas": 2.0, "bijak": 2.0, "bijaksana": 2.2,
    "profesional": 2.2, "responsif": 2.0, "efektif": 2.0, "efisien": 2.0,
    "handal": 2.0, "terpercaya": 2.2, "istimewa": 2.2, "sempurna": 2.5,
    "memuaskan": 2.0, "memukau": 2.2, "membanggakan": 2.5, "semangat": 1.8,
    "maju": 1.6, "maju terus": 2.0, "jaya": 1.8, "semakin melayani": 2.2,
    # Multi-Domain Pujian (Gaming, Pop Culture, Gadget, Kuliner, Olahraga)
    "gg": 2.2, "ggwp": 2.5, "ez win": 2.2, "gameplay ciamik": 2.5, "mekanik dewa": 2.5, "dewa": 2.2,
    "worth it": 2.2, "value for money": 2.2, "recomended": 2.2, "recommended": 2.2,
    "nagih": 2.0, "enak parah": 2.5, "keren parah": 2.8, "dewa parah": 2.8, "gokil parah": 2.8,
    "gurih": 2.0, "medok": 2.0, "porsi puas": 2.2,
    "akting keren": 2.2, "visual memukau": 2.5, "soundtrack keren": 2.2, "alur menarik": 2.2,
    "podkes daging": 2.5, "daging semua": 2.5, "edukatif": 2.2, "bermanfaat": 2.0, "menginspirasi": 2.2,
    "lari lancar": 2.0, "finish strong": 2.5, "personal best": 2.5, "pace mantap": 2.2,
    # Emojis Praise
    "❤️": 2.0, "👏": 2.0, "🏆": 2.5, "🙌": 1.8, "😍": 2.0, "🥰": 2.0,
    "🎉": 2.0, "🥇": 2.5, "🥳": 2.0, "✨": 1.5, "🤍": 1.8, "🇮🇩": 1.5,
    "👍": 1.8, "💪": 1.8, "💖": 2.0, "💯": 2.2, "🤝": 1.5, "👑": 2.2, "🔥": 1.8
}

# ============================================================
# 2. COMPLAINT LEXICON (Bobot Skor +1 sampai +3)
# ============================================================
COMPLAINT_DICT = {
    # Gangguan Layanan KAI & Operasional Kereta
    "delay": 2.8, "terlambat": 2.5, "keterlambatan": 2.5, "telat": 2.2,
    "mogok": 2.8, "tertahan": 2.5, "anjlok": 3.0, "mati ac": 2.8, "ac mati": 2.8,
    "ac panas": 2.8, "gerbong panas": 2.8, "gerah": 2.2, "kepanasan": 2.2,
    "mati lampu": 2.5, "colokan mati": 2.2, "colokan rusak": 2.5,
    "kursi tegak": 2.2, "kursi sempit": 2.2, "kursi keras": 2.2, "pegel": 2.0,
    "pegal": 2.0, "sakit pinggang": 2.5, "adu dengkul": 2.5, "sempit": 1.8,
    "toilet bau": 2.8, "toilet kotor": 2.8, "bau pesing": 2.8, "bau": 1.8,
    "kotor": 2.0, "jorok": 2.2, "kumuh": 2.0, "berisik": 2.0, "bising": 2.0,
    # Masalah Tiket, Aplikasi & Finansial
    "war tiket": 2.0, "tiket habis": 2.5, "ludes": 2.0, "calo": 2.8,
    "aplikasi error": 2.8, "app error": 2.8, "access error": 2.8, "error": 2.2,
    "lemot": 2.2, "server down": 2.8, "crash": 2.5, "gagal bayar": 2.8,
    "tidak bisa bayar": 2.5, "tidak bisa booking": 2.8, "tidak bisa pesan": 2.5,
    "gagal pesan": 2.5, "refund lama": 2.8, "refund dipotong": 2.5, "potongan refund": 2.0,
    "dibatalkan": 2.2, "batal sepihak": 2.8, "mahal": 2.2, "kemahalan": 2.5,
    "mahal banget": 2.8, "tiket mahal": 2.5, "tarif naik": 2.2, "kenaikan harga": 2.2,
    "rugi": 2.0, "buang duit": 2.2, "buang waktu": 2.2, "kecewa": 2.5, "mengecewakan": 2.8,
    # Sikap Petugas & Pelayanan
    "judes": 2.8, "galak": 2.5, "petugas kasar": 2.8, "tidak sopan": 2.5,
    "arogan": 2.8, "perlakuan tidak enak": 2.8, "tidak ramah": 2.5, "cuek": 2.2,
    "lambat": 2.0, "pelayanan buruk": 2.8, "buruk": 2.2, "jelek": 2.0,
    "parah": 2.5, "parah banget": 2.8, "kacau": 2.2, "bobrok": 2.5, "payah": 2.2,
    "antre panjang": 2.2, "antri panjang": 2.2, "antrean panjang": 2.2,
    "desak desakan": 2.2, "berdesakan": 2.2, "panik": 1.8,
    # Frustrasi Netizen & Kata Keluhan
    "kok belum": 2.2, "kok lama": 2.5, "kenapa lama": 2.5, "tiap hari ngecek": 2.2,
    "susah banget": 2.2, "ribet": 2.2, "ribet banget": 2.5, "kapok": 2.5,
    "nyesel": 2.2, "nyesal": 2.2, "capek": 2.0, "cape": 2.0, "lelah": 1.8,
    # Multi-Domain Keluhan (Gaming, Politik, Gadget, Kuliner, dll)
    "dark system": 2.8, "beban tim": 2.5, "cheater": 2.8, "lose streak": 2.5, "bocil epik": 2.5,
    "overheat": 2.8, "throttling": 2.5, "boros baterai": 2.8, "baterai boros": 2.8,
    "kamera burik": 2.5, "layar bergaris": 2.8, "green screen": 2.8, "bloatware": 2.5,
    "hambar": 2.5, "tidak enak": 2.5, "amis": 2.5, "porsi sedikit": 2.2, "overpriced": 2.5,
    "zonk": 2.5, "menyesal": 2.2, "kecewa parah": 2.8, "blunder": 2.5, "janji palsu": 2.8,
    "cawe-cawe": 2.5, "korupsi": 2.8, "pajak naik": 2.8, "gaji kecil": 2.5, "susah kerja": 2.5,
    "jalan rusak": 2.8, "asap pekat": 2.8, "kabut asap": 2.8, "karhutla": 2.8,
    # Makian & Umpatan
    "tolol": 2.8, "goblok": 2.8, "bego": 2.5, "idiot": 2.5, "anjing": 2.8,
    "kontol": 3.0, "bangsat": 2.8, "brengsek": 2.5, "bajingan": 2.8, "tai": 2.5,
    # Emojis Complaint
    "😡": 2.2, "🤮": 2.5, "😭": 1.8, "🤬": 2.5, "👎": 2.0, "😤": 1.8,
    "💩": 2.2, "🤡": 2.2, "💔": 1.8, "💀": 1.8, "🤦": 1.8, "🤢": 2.2, "🖕": 3.0
}

# ============================================================
# 3. QUESTION LEXICON (Kata Tanya & Penanda Pertanyaan)
# ============================================================
QUESTION_DICT = {
    # 5W1H Standar
    "apa": 1.5, "apakah": 2.0, "kenapa": 1.8, "mengapa": 2.0, "bagaimana": 2.0,
    "gimana": 1.8, "kapan": 2.0, "kapankah": 2.2, "dimana": 1.8, "dimanakah": 2.2,
    "kemana": 1.8, "kemanakah": 2.2, "darimana": 1.8, "darimanakah": 2.2,
    "siapa": 1.8, "siapakah": 2.2, "berapa": 2.0, "berapakah": 2.2, "berapaan": 1.8,
    "mana": 1.5, "manakah": 2.0, "kok bisa": 2.0,
    # Pertanyaan Verifikasi & Kemungkinan
    "bolehkah": 2.2, "bisakah": 2.0, "adakah": 2.0, "ngapain": 1.8, "akankah": 2.2,
    "benarkah": 2.2, "mungkinkah": 2.2, "haruskah": 2.2, "perlukah": 2.2,
    "sudahkah": 2.2, "belumkah": 2.2, "dapatkah": 2.2, "seberapa": 2.0,
    "bisa gak": 2.2, "bisa tidak": 2.2, "ada gak": 2.0, "ada tidak": 2.0,
    "boleh gak": 2.2, "boleh tidak": 2.2, "berlaku gak": 2.2,
    # Domain KAI: Permintaan Informasi Tiket, Jadwal & Aturan
    "tiket kapan": 2.8, "kapan buka": 2.8, "kapan dibuka": 2.8, "kapan dijual": 2.8,
    "kapan rilis": 2.8, "kapan mulai": 2.5, "kapan jadwal": 2.5, "kapan tersedia": 2.5,
    "belum dibuka ya": 2.5, "belum ada ya": 2.5, "kapan bisa dipesan": 2.8,
    "bisa dipesan kapan": 2.8, "h berapa": 2.5, "h-berapa": 2.5, "jam berapa": 2.5,
    "jadwal kereta": 2.2, "info tiket": 2.5, "beli tiket": 2.0, "harga tiket": 2.2,
    "tarif berapa": 2.2, "rute mana": 2.2, "stasiun mana": 2.0, "transit dimana": 2.5,
    "cara pesan": 2.5, "cara booking": 2.5, "cara refund": 2.5, "cara reschedule": 2.5,
    "cara pembatalan": 2.5, "syarat bagasi": 2.5, "syarat ibu hamil": 2.5, "syarat hewan": 2.5,
    "bawa sepeda": 2.2, "bawa peliharaan": 2.2, "reduksi": 2.0, "tarif reduksi": 2.5,
    "promo nataru": 2.2, "diskon tiket": 2.2, "ada promo": 2.2, "ada diskon": 2.2,
    "izin bertanya": 2.8, "mau tanya": 2.8, "nanya dong": 2.5, "nanya min": 2.5,
    "tanya min": 2.5, "info loker": 2.5, "rekrutmen kai": 2.5, "kapan pengumuman": 2.5,
    "ada yang tahu": 2.5, "ada yang tau": 2.5, "kira-kira kapan": 2.5, "kira kira kapan": 2.5,
    # Multi-Domain Pertanyaan
    "spill": 2.2, "spill harga": 2.5, "spill link": 2.5, "beli dimana": 2.5, "beli dmana": 2.5,
    "lokasi dimana": 2.5, "resepnya apa": 2.2, "bumbu apa": 2.2, "build apa": 2.2,
    "settingan apa": 2.2, "spek apa": 2.2, "tayang dimana": 2.5, "nonton dimana": 2.5,
    "judul lagunya": 2.5, "judul ost": 2.5, "cara daftar": 2.5, "open gate jam berapa": 2.5,
    # Emojis Question
    "❓": 2.5, "❔": 2.0, "🤔": 1.5
}

# ============================================================
# 4. SUGGESTION LEXICON (Kata Saran & Permohonan Konstruktif)
# ============================================================
SUGGESTION_DICT = {
    # Kata Benda Saran
    "saran": 2.5, "saranku": 2.5, "usul": 2.5, "usulan": 2.5, "usulku": 2.5,
    "rekomendasi": 2.5, "masukan": 2.5, "pertimbangan": 2.0, "solusi": 2.0,
    "anjuran": 2.2, "himbauan": 2.2, "imbauan": 2.2, "nasihat": 2.0, "ide": 1.8,
    "alternatif": 2.0, "koreksi": 2.0, "aspirasi": 2.2,
    # Kata Modal / Anjuran
    "sebaiknya": 2.5, "seharusnya": 2.2, "mending": 2.0, "mendingan": 2.0,
    "lebih baik": 2.5, "alangkah baiknya": 2.8, "hendaknya": 2.5, "baiknya": 2.2,
    "ada baiknya": 2.5, "sepatutnya": 2.2, "seyogianya": 2.5, "selayaknya": 2.2,
    "idealnya": 2.2, "mestinya": 2.0, "harusnya": 2.0,
    # Permohonan & Harapan
    "tolong": 2.0, "mohon": 2.2, "harap": 2.0, "diharapkan": 2.2, "dimohon": 2.2,
    "ditunggu": 1.8, "coba": 1.8, "cobalah": 2.0, "usahakan": 2.2, "diusahakan": 2.2,
    "upayakan": 2.2, "pastikan": 2.0, "semoga": 2.0, "moga": 1.8, "kami harap": 2.5,
    "berharap": 2.0, "mudah-mudahan": 2.0,
    # Domain KAI: Usulan Kebijakan, Rute & Fasilitas
    "tambah gerbong": 2.8, "tambah jadwal": 2.8, "tambah trip": 2.8, "tambah rute": 2.8,
    "buka rute": 2.8, "perpanjang relasi": 2.8, "perpanjang rute": 2.8, "reaktivasi": 2.8,
    "aktifkan kembali": 2.8, "ganti kursi": 2.8, "ganti gerbong": 2.8, "perbanyak gerbong": 2.5,
    "ekonomi new generation": 2.2, "kursi putar": 2.5, "turunkan tarif": 2.5,
    "gerbong khusus wanita": 2.8, "sediakan lift": 2.5, "ramah disabilitas": 2.5,
    "buat lift": 2.5, "fasilitas lansia": 2.5, "perbanyak stop kontak": 2.5,
    "perbaiki aplikasi": 2.8, "update aplikasi": 2.5, "tingkatkan kebersihan": 2.5,
    "adain rute": 2.5, "adain promo": 2.5, "bikin rute": 2.5,
    # Tindakan Korektif & Perbaikan
    "evaluasi": 2.5, "dievaluasi": 2.5, "perbaiki": 2.5, "diperbaiki": 2.5,
    "benahi": 2.5, "dibenahi": 2.5, "rombak": 2.2, "dirombak": 2.2,
    "tingkatkan": 2.2, "ditingkatkan": 2.2, "tinjau": 2.2, "ditinjau": 2.2,
    "kawal": 2.0, "dikawal": 2.0, "prioritas": 2.0, "prioritaskan": 2.2,
    "optimalkan": 2.2, "perbarui": 2.0, "tertibkan": 2.2, "rapikan": 2.0,
    # Masa Depan & Target
    "kedepannya": 2.2, "ke depannya": 2.2, "kedepan": 2.0, "ke depan": 2.0,
    "selanjutnya": 1.8, "kalau bisa": 2.2, "kalo bisa": 2.2, "sekiranya": 2.0,
    "perlu": 1.6, "butuh": 1.6,
    # Multi-Domain Saran
    "bikin part": 2.5, "bikin season": 2.5, "lanjut part": 2.5, "review lagi": 2.5,
    "bahas lagi": 2.5, "coba mampir": 2.5, "cobain ke": 2.5, "next bahas": 2.8,
    "next review": 2.8, "next collab": 2.8, "buff hero": 2.5, "nerf hero": 2.5,
    "perbaiki matchmaking": 2.8, "update software": 2.5, "turunkan pajak": 2.8,
    "perbaiki jalan": 2.8, "kawal tuntas": 2.5, "usut tuntas": 2.8
}

# ============================================================
# POLA SARKASME / INCONGRUITY (Ketidaksesuaian Semantik)
# ============================================================
SARCASM_TRIGGER_WORDS = {
    "keren", "mantap", "hebat", "terima kasih", "makasih", "apresiasi",
    "salut", "respect", "luar biasa", "top", "juara", "gokil", "bangga"
}

NEG_SITUATION_WORDS = {
    "delay", "terlambat", "mogok", "anjlok", "mati ac", "ac mati", "panas",
    "gerah", "rusak", "error", "server down", "tiket habis", "calo", "ludes",
    "judes", "mahal", "kemahalan", "refund lama", "batal", "toilet bau", "pegel",
    "melonjak", "melambung", "meroket", "mati lampu", "padam", "mati", "hancur",
    "dark system", "lose streak", "overheat", "throttling", "boros baterai",
    "korupsi", "pajak naik", "susah kerja", "nganggur", "karhutla", "kabut asap"
}
