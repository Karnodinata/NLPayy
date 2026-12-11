import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv('Dataset/dataset_general_corpus.csv')
df['len'] = df['komentar_bersih'].str.len()
df_filtered = df[(df['len'] >= 15) & (df['len'] <= 300)].copy()

sampled = df_filtered.groupby('kategori_komentar').apply(
    lambda x: x.sample(min(75, len(x)), random_state=42), include_groups=False
).reset_index()

sampled = sampled[['kategori_komentar', 'komentar_raw', 'komentar_bersih']].copy()
sampled = sampled.reset_index(drop=True)

# ============================================================
# GOLD STANDARD MANUAL LABELS (by AI — full context analysis)
# Label categories: complaint, praise, question, suggestion
# ============================================================
# Format: id -> correct_label
# COMPLAINT = Keluhan, kritik, ketidakpuasan, protes, kekecewaan, sarkasme negatif
# PRAISE    = Pujian, apresiasi, dukungan, semangat, terima kasih, komentar positif
# QUESTION  = Pertanyaan langsung, meminta info, klarifikasi, ragu-ragu
# SUGGESTION= Saran, usulan, permintaan fitur/konten, rekomendasi konstruktif

manual_labels = {
    # === COMPLAINT ===
    0: 'complaint',   # "Kok muat perute" – keluhan singkat
    1: 'complaint',   # "Tambahan, film Avatar..." – opini kritis
    2: 'complaint',   # "Lu mending fokus urusan channel lu..." – kritik keras
    3: 'complaint',   # "Ha ni moon ga masalah sih" – meremehkan/komentar negatif
    4: 'complaint',   # "Kasian, padahal udah susah bantuin jadi presiden..." – ekspresi ketidakpuasan
    5: 'complaint',   # "Eh malah gw ketemu popol ngeselin..." – keluhan gameplay
    6: 'complaint',   # "gk jauh beda setahun mah..." – meremehkan upgrade
    7: 'complaint',   # "Ucup ketemu komedian malah mode serius..." – komentar negatif
    8: 'suggestion',  # "Coba satukan dr. Tirta dan dr. Gia plisss" – request/saran konten
    9: 'praise',      # "selamat kerja keras kapten" – pujian/dukungan
    10: 'complaint',  # "gua bukan coach gua bukan analis..." – keluhan
    11: 'suggestion', # "Klo memang keliru debat terbuka dong..." – saran/usulan debat
    12: 'suggestion', # "Bahas pa Tarno tod..." – request konten
    13: 'complaint',  # "Kelihatan bela ya bro" – tuduhan/kritik
    14: 'complaint',  # "SiPur itu robot keserakahan..." – kritik keras
    15: 'complaint',  # "gua kira apaan njir" – ekspresi kekecewaan/kebingungan negatif
    16: 'complaint',  # "Nah ini baru bener gak kaya ditiktok..." – kritik platform lain
    17: 'complaint',  # "Pada nonton video Bennix deh..." – narasi kritis terhadap Singapura
    18: 'complaint',  # "MANTAV BARU NIH KORUPSI MERAH PUTIH..." – kritik keras korupsi
    19: 'complaint',  # "Infinix gt 30 pro kok gak masuk bang" – keluhan tidak dibahas
    20: 'complaint',  # "Meskipun gw agak bingung..." – keluhan sulit dipahami
    21: 'complaint',  # "Pengen beli A07 tapi pas dapat harga..." – keluhan pengalaman buruk belanja
    22: 'complaint',  # "1 47 42 malah 22nya ini dr tirta" – komentar negatif timestamp
    23: 'suggestion', # "gw butuh bahasan aulus revamp" – request konten
    24: 'complaint',  # "Jogging doang di pagi seminggu..." – keluhan diskriminasi sosial
    25: 'complaint',  # "Acara buang ke laut aja.dasar goblok" – kritik kasar
    26: 'praise',     # "Mengalah bukan berarti kalah" – kalimat motivasi/pujian
    27: 'complaint',  # "GERUNG SEKARANG HORMAT DI PEMERINTAHAN BAJINGAN..." – kritik keras
    28: 'suggestion', # "Bang Hanif ajakin bang muslim..." – request kolaborasi
    29: 'complaint',  # "Ya, trus rakyat dijajah pejabatnya sendiri..." – keluhan/kritik
    30: 'complaint',  # "act out nya itu loh" – kritik akting
    31: 'suggestion', # "Bang cobain bebek Ali borme..." – rekomendasi kuliner
    32: 'complaint',  # "gila emang ternyata gw ojol aza ngerti..." – kritik kejaksaan
    33: 'suggestion', # "Bang, jadiin langganan aja wes" – saran
    34: 'complaint',  # "sekarang harganya malah naik..." – keluhan harga naik
    35: 'praise',     # "dr. Gia dr. Tirta view nya jutaan" – pujian popularitas
    36: 'suggestion', # "setuju Boss... yg penting jangan pinjol" – saran/setuju
    37: 'complaint',  # "Mundur Untuk Maju, Let See" – sarkasme
    38: 'complaint',  # "Haii...koruptor koruptor..." – ekspresi marah terhadap koruptor
    39: 'complaint',  # "Menurut gw folklore nya kureng bgt..." – kritik konten
    40: 'complaint',  # "Malarangeng banyak gaya doang" – kritik
    41: 'question',   # "ghost ga ikut perang ya bang" – pertanyaan
    42: 'question',   # "Ada yg di potong ya" – pertanyaan
    43: 'complaint',  # "IQ 78 itu Wowo..." – kritik/penghinaan
    44: 'complaint',  # "Vivo V60 2025 seperti nya masih recommended" – meragukan
    45: 'complaint',  # "Ternyata yg koment disini lbh byk genk Jokowi..." – keluhan/kritik
    46: 'complaint',  # "wkwkwk sadis tapi bener sih" – komentar negatif tapi mengiyakan
    47: 'praise',     # "Nggak pernah nggak lucu nih mereka" – pujian
    48: 'complaint',  # "tiap CIO MBG pidato harganya naik 1 juta" – keluhan harga
    49: 'praise',     # "Kerasa bet vibe nya kalo make headphone..." – pujian produk
    50: 'complaint',  # "bang aku telat ngga kata herlambang" – keluhan telat
    51: 'complaint',  # "buset cpu spek begitu aja cpu usage..." – keluhan performa CPU
    52: 'complaint',  # "ril banget penyakitan driver ASUS..." – keluhan driver
    53: 'complaint',  # "Saya memang pusing dengar Rumus nya..." – keluhan kebingunan ekonomi
    54: 'praise',     # "GW SUKA GAYA LO GW SUBSCRIBE" – pujian/subscribe
    55: 'complaint',  # "Udah bener niat lari, malah masuk komunitas" – ironi/keluhan
    56: 'praise',     # "Dokter tersayang 1, dokter tersayang 2 Dr. Gia" – pujian
    57: 'complaint',  # "2029 Geng Solo jilid 2 bangkit!" – sarkasme/kritik politik
    58: 'complaint',  # "sebenarnya gua juga takut kalo balik lagi ke krisis 1998..." – kekhawatiran/keluhan
    59: 'complaint',  # "Rocky sudah tak menggerung lagi..." – kritik
    60: 'complaint',  # "9 naga 1 orang BAEK" – sarkasme/kritik
    61: 'complaint',  # "Negeri morat marit" – keluhan kondisi negara
    62: 'complaint',  # "boikot singapura" – protes/ajakan boikot
    63: 'complaint',  # "Jgn suka dulu....teddy masih ada lohhh..." – peringatan negatif
    64: 'suggestion', # "UP dr tirta bawain endangerment" – request konten
    65: 'complaint',  # "yaudah sih gua mah cuma ngejelasin" – merendah/komentar defensif
    66: 'complaint',  # "acting nya apasih banget" – kritik akting
    67: 'suggestion', # "Bang regi cobaa menangin rahasia dongg" – request konten
    68: 'complaint',  # "saya gk percaya sama antek2 asing..." – ekspresi ketidakpercayaan
    69: 'complaint',  # "Yah, takluk sama prabowo. Dungu" – kritik/penghinaan
    70: 'complaint',  # "Simplenya sih ufo itu..." – opini panjang tapi bernada merendahkan
    71: 'complaint',  # "Saya gak jadi beli hp bang david..." – keluhan finansial
    72: 'complaint',  # "ITU YG HITAM BIJI PISANG BG..." – koreksi yang bernada tidak senang
    73: 'complaint',  # "4.23.43 kaya rembo bang" – komentar negatif/ejekan
    74: 'praise',     # "iya,pantes direkrut tim esport" – pujian

    # === PRAISE ===
    75: 'complaint',  # "Palalu juara piala dunia dipantatin Bellingham" – ironi negatif/ejekan
    76: 'praise',     # "bang windah ganteng pas main codmw4" – pujian penampilan
    77: 'praise',     # "Dukung pak prabowi" – dukungan
    78: 'complaint',  # "bagus internet di putus" – sarkasme negatif
    79: 'suggestion', # "Kalau nunggu amanah ya sama saja rakyat..." – saran/ajakan aktif
    80: 'complaint',  # "Shaq meresahkan" – keluhan/kritik terhadap Shaq
    81: 'praise',     # "what a masterpiece!" – pujian
    82: 'question',   # "Kpan upload video" – pertanyaan upload
    83: 'praise',     # "Assalamualaikum warahmatullahi... Sehat selalu..." – doa & pujian
    84: 'praise',     # "AKHIRNYAA YANG DITUNGGU TUNGGU BANGG..." – antusias & pujian
    85: 'praise',     # "Murah n klhtan sedap" – pujian makanan
    86: 'praise',     # "Bersyukur BANGETT lo niko..." – pujian & syukur
    87: 'praise',     # "kwkwkwk baru muncul" – pujian lucu/hiburan
    88: 'praise',     # "Hai Kaka miawaug" – sapa/dukungan
    89: 'praise',     # "Anjir ngakak parah" – pujian lucu
    90: 'complaint',  # "makin bulet nex carlos" – ejekan/komentar penampilan negatif
    91: 'question',   # "Tot lu kemnaaaa" – pertanyaan keberadaan
    92: 'complaint',  # "Emang harus ori dari FIFA baru bisa juara, ya salammmm" – sarkasme
    93: 'suggestion', # "Kalau mainnya kayak tadi malam mungkin kita akan selesai..." – saran evaluasi
    94: 'praise',     # "keren bang, paiha gasabar liatnya..." – pujian & antusias
    95: 'suggestion', # "budget?? ,, cba join discord gtid..." – saran join komunitas
    96: 'suggestion', # "Updlod tod udah juara mpl juga" – request update konten
    97: 'praise',     # "Ownernya masak langsung dirumah..." – pujian konten kuliner
    98: 'suggestion', # "Next manga Chainsawman" – request konten
    99: 'praise',     # "WE TRUST WITH HERTOD, CONGRATS BANG JUARA MPL" – pujian/selamat
    100: 'praise',    # "Halo bang windah" – sapa/pujian
    101: 'question',  # "Xiaomi 14T bagus ga" – pertanyaan review
    102: 'praise',    # "Selama perjalanan dia mencari cerita lucu..." – narasi positif
    103: 'praise',    # "Mantap pencerahannya dg hitungan" – pujian edukasi
    104: 'complaint', # "Ini mah iklan APK" – tuduhan iklan/negatif
    105: 'praise',    # "pria liverpool itu lagi" – pujian/akrab positif
    106: 'praise',    # "Ijin share ya bang sehat selalu" – izin share + doa baik
    107: 'praise',    # "Jujur game call of duty makin kesini makin gila makin keren" – pujian game
    108: 'praise',    # "ya tepat sekali" – mengiyakan/setuju positif
    109: 'praise',    # "Mantaabbb.. Pak Prabowo Presidenku..." – pujian & dukungan
    110: 'complaint', # "Ikut lari biar sehat dikatain fomo..." – keluhan diskriminasi sosial
    111: 'praise',    # "Gw blm bisa blg lu hebat sih fer sampe gw liat lu konstan..." – pujian bersyarat & mendalam
    112: 'complaint', # "Game propaganda jingggg" – kritik/tuduhan
    113: 'complaint', # "fungsi ny agak beda" – koreksi/kritik
    114: 'praise',    # "karyawan tetap ini lagi wkwkwk seru seru" – pujian/hiburan
    115: 'praise',    # "Parung panjang hadir" – sapa positif
    116: 'praise',    # "Serunya nonton tanpa skip..." – pujian konten
    117: 'complaint', # "Prabowo gibran ngentot" – penghinaan
    118: 'complaint', # "NOOOOOOOOOO CAPT PRICEEEE" – ekspresi sedih/kecewa terhadap karakter
    119: 'praise',    # "stay di ngepad7" – dukungan
    120: 'praise',    # "Letsgooo gak sabarrrr" – antusias/pujian
    121: 'praise',    # "Nggak juga, itu tergantung skill..." – pujian skill
    122: 'complaint', # "Toko gunung agung is best joke in 2025 wkwkwk" – sarkasme/kritik
    123: 'suggestion',# "buat bioskop donk kayaknya seru" – saran bisnis
    124: 'praise',    # "seru bgtttt aaargggh" – antusias/pujian
    125: 'praise',    # "jaksa luar biasa." – pujian
    126: 'praise',    # "Mainnya kurangin banyak alasannya bang..." – kritik halus tapi ada rasa respect
    127: 'question',  # "Saran hp tahun 2026" – meminta rekomendasi
    128: 'praise',    # "ah finally gung" – pujian/lega
    129: 'praise',    # "2 33 Random Kid ahhhhhhh meme GG GAMING KAMU BANG" – pujian gaming
    130: 'complaint', # "Mnding beli beras" – sarkasme/kritik tidak relevan
    131: 'praise',    # "GG kamu orang pertama yang hattrick pake halland..." – pujian
    132: 'praise',    # "Coach Belanda yang main anak anak Belanda Mantap coach" – pujian
    133: 'suggestion',# "harus d undang lagiii" – request tamu
    134: 'complaint', # "Kaku bener aktingnya" – kritik akting
    135: 'praise',    # "packing kayu aman" – pujian packaging
    136: 'praise',    # "mantap memang mamankku 3" – pujian
    137: 'praise',    # "Gw udh 4X ngab ngulang trs lucu aja..." – pujian konten
    138: 'question',  # "tutorial install drivernya" – meminta tutorial
    139: 'praise',    # "Seruuuuu ...nih debat meja bundar...." – pujian acara
    140: 'praise',    # "TERIMAKASIH SUDAH MAEN 3 BEK" – pujian taktik
    141: 'praise',    # "Allah sudah mengatur semua ini..." – pujian + syukur religi
    142: 'praise',    # "hebat kmu bang tod tiba jdi analis" – pujian
    143: 'suggestion',# "akhirnya bahas monitor lagi" – antusias request tema
    144: 'complaint', # "mungkin karna jarang yg pake jadinya wr msh bagus2 sih..." – defensif/komentar negatif
    145: 'complaint', # "Tergantung orangnya" – netral negatif/relativisme
    146: 'praise',    # "mantap el profesor" – pujian
    147: 'question',  # "Info nama resto" – pertanyaan info
    148: 'complaint', # "Ya mangkanya sekolah bolon" – ejekan/kritik
    149: 'praise',    # "Collab ini pun terjadi setelah Mamank Kuliner..." – narasi positif pujian

    # === QUESTION ===
    150: 'question',  # "ini yang gw mau coba berpendapat kalau rupiah lemah..." – pertanyaan panjang
    151: 'complaint', # "Atas dasar apa bro? Aot yg overrated" – bantahan/kritik
    152: 'praise',    # "Setelah nonton liputan6 yg pak ET..." – pujian insight
    153: 'question',  # "oi tod yi sun shin gold lane gmna itu?" – pertanyaan gameplay
    154: 'question',  # "buat beli USD, kalau pakai sejenis BCA pocket..." – pertanyaan finansial
    155: 'complaint', # "Ternytaaaa...uang kita banyaaaakkk.. Percayaaaaaa...??" – sarkasme/ironi
    156: 'suggestion',# "Bangg kapan undang SEEN boy grup indo..." – request tamu
    157: 'praise',    # "Kok kepikiran juga ya bang yandy..." – pujian kreativitas
    158: 'question',  # "Bang, gw pengen beli hp..." – pertanyaan hp second
    159: 'question',  # "Dok, kenapa kok maaf put ing terasa nyeri..." – pertanyaan medis
    160: 'question',  # "Aku gak bisa olahraga dibawah matahari..." – pertanyaan medis
    161: 'complaint', # "Hallo kak,,saya punya penawaran harga..." – spam/promosi (buang → complaint/noise)
    162: 'question',  # "mau nanya dong temen budget 2jt mau tuker tambah..." – pertanyaan hp
    163: 'complaint', # "Bosan banget sejak.zaman orba..." – keluhan panjang
    164: 'complaint', # "cair apanya ? itu syarat ketentuan berlaku..." – komentar sinis/kritik
    165: 'question',  # "Out of topic ya, penasaran. Itu video raymond asli..." – pertanyaan teknis
    166: 'question',  # "ml cuman bisa 60fps ya bg?" – pertanyaan teknis
    167: 'question',  # "Bang tripod rusak?" – pertanyaan
    168: 'question',  # "mau tanya, apakah benar mata minus di larang olahraga berat?" – pertanyaan medis
    169: 'complaint', # "Nonton videonya ga lu? Indonesia itu ga ada oil refinerynya..." – koreksi/kritik
    170: 'question',  # "ya gimana gak berani, dia rookie nya by umur 24..." – opini panjang tapi berupa analisis
    171: 'suggestion',# "Dr Tirta dr gia? Dr Aisah Dahlan juga Doong..." – request tamu
    172: 'question',  # "Tatanan nusantara baru bukan omong kosong ?" – pertanyaan retoris
    173: 'question',  # "Tidak boleh punya prasangka baik dan buruk dengan PBB soal MBG..." – pertanyaan panjang
    174: 'question',  # "Di Indo beli saham, kalau jeblok agent nya di kejar2?" – pertanyaan
    175: 'question',  # "Pertanyaan Besar Saya, yang jadi Hakim Blajar ga sih?" – pertanyaan
    176: 'question',  # "Apakah modal kita aman jk panjang di pasar modal..." – pertanyaan investasi
    177: 'question',  # "Katanya para penonton pada tau tempatnya. Emangnya itu tokonya apa?" – pertanyaan
    178: 'question',  # "sepertinya ada yg dipotong???" – pertanyaan
    179: 'complaint', # "ini si jelek2nya kalo indonesia beneran bubar..." – kekhawatiran/keluhan
    180: 'complaint', # "gym 5tahun? Hasilnya kayak difoto? Sangat tidak yakin broo" – skeptis/kritik
    181: 'question',  # "kenapa negri ini di pimpin orang orang tua..." – pertanyaan retoris/kritik
    182: 'question',  # "Jadi pilih Singapore atau negara sendiri?" – pertanyaan
    183: 'question',  # "Huuuuuu haaaaaahhhh.... Lari pakai spatu?? Cekerman dong..." – pertanyaan/request
    184: 'question',  # "Bang beli hp di online shop worth it ga sih di apk erafone?" – pertanyaan
    185: 'question',  # "punya tecno camon 50 pro 5g dicolong orang..." – pertanyaan rekomendasi
    186: 'question',  # "Cerdik atau licik?" – pertanyaan retoris
    187: 'question',  # "Kalau Samsung A06 5g masih recommended gak?" – pertanyaan review
    188: 'question',  # "Ekonometrika kan biasanya di semester akhir S1 kan?" – pertanyaan
    189: 'question',  # "bang mau tanya, gimana cara pause update sampai tahun 2077?" – pertanyaan teknis/humor
    190: 'question',  # "Bang minta saran hp harga 3,7 juta..." – pertanyaan rekomendasi
    191: 'question',  # "koh pertanyaan gw d luar konteks, kamera apa yang d pakai..." – pertanyaan teknis
    192: 'complaint', # "Masih males belajar inul? Tenang... Sini saya yang inulin..." – spam/promosi negatif
    193: 'complaint', # "Mbah wowo hanya modal yakin saja terkait MBG..." – kritik
    194: 'complaint', # "Nggak ah, mereka bisa lebih dari itu untuk Thailand..." – bantahan/kritik
    195: 'question',  # "Ini gambaran kecil kenapa hak cipta film itu sangat mahal" – pernyataan tapi konteks tanya-tanya
    196: 'praise',    # "Gilssss Padahal gambarnya es semua tapi kok nyampenya hangat..." – pujian konten
    197: 'complaint', # "Entahlah apakah ini naluri bertahan hidup..." – refleksi negatif/galau
    198: 'question',  # "akhirnya tempat yang ke sekian kali......udah ada kemajuan signifikan???" – pertanyaan
    199: 'question',  # "emank e loe purbaya ??? mewakili banget wkwkwk" – pertanyaan/humor
    200: 'question',  # "dokk.. sakit tulang ekor masih aman buat lari ga?" – pertanyaan medis
    201: 'question',  # "apa cocok u editing video?" – pertanyaan
    202: 'question',  # "Apakah minum minuman beralkohol bersoda setelah makan buah durian..." – pertanyaan medis
    203: 'question',  # "flat foot kaki bebek itu bisa di sembuhin gak dok?" – pertanyaan medis
    204: 'question',  # "tod,kode promo todshop apa nih?" – pertanyaan info
    205: 'complaint', # "seneng banget, tp ada dasarnya, bukan sekedar buka mulut..." – kritik/sindiran
    206: 'question',  # "Kalau udah di inul tuh, ada kekurangan nya kah..." – pertanyaan teknis
    207: 'question',  # "Emang rekomendasi 07 07 Izinn kakkk mau tanya itu apaa yaa?" – pertanyaan
    208: 'question',  # "tecno camon 40 pro 5G apakah masih recomend bang?" – pertanyaan review
    209: 'question',  # "Jujur, sebagian besar orang mau demem sama cewek baddie, bukan?" – pertanyaan retoris
    210: 'question',  # "Apakah wanita dibawah 17 tahun yang hamil..." – pertanyaan medis
    211: 'question',  # "kalo compare sama AOC 24G50Z2 gimana? harga udah sama..." – pertanyaan perbandingan produk
    212: 'question',  # "dok,mau nanya !kami kerjanya melangsir barang pakek pundak..." – pertanyaan medis
    213: 'complaint', # "Poco M7 Pro 5G Kau melupakan aku, Mr. Brendi?!" – keluhan diabaikan
    214: 'complaint', # "berisik bnget pencapaianmu apa? hasilmu apa?" – kritik keras
    215: 'question',  # "Akankah w game ?" – pertanyaan
    216: 'question',  # "Kalo agung suka membaca? Agung gunung toko.. legit best part" – pertanyaan + pujian
    217: 'question',  # "Bang outfit mu dari signore KA? Rata rata mirip punya gw" – pertanyaan
    218: 'question',  # "2 54 matanya gpp tuh?" – pertanyaan
    219: 'question',  # "bang,,mau tanya kenapa Smart Tv saya Aplikasi Mola nya Hilang?" – pertanyaan teknis
    220: 'question',  # "Knp sih gak yg demo semua pada diem diem aja" – pertanyaan retoris
    221: 'question',  # "Kapan up video lagi oi" – pertanyaan update
    222: 'question',  # "Lo cobain dulu aja nasi kebuli nya..." – saran + pertanyaan implisit
    223: 'question',  # "Kok bisa mikir gitu?" – pertanyaan
    224: 'question',  # "bang, mau tanya dong. kalau kita INUL apakah Lisensi OFFICE bakal ilang?" – pertanyaan teknis

    # === SUGGESTION ===
    225: 'complaint', # "Ga usah low jelasin udah malas gua lihat." – keluhan/penolakan
    226: 'complaint', # "Fix nagih, TON 4D ! Kemenangan meledak..." – spam judi/iklan → complaint
    227: 'question',  # "Barudak chiken bang. Chiken katsunya" – bertanya/request rekomendasi
    228: 'praise',    # "Untung beli poco x8 pro 12 512 pas hari pertama..." – pujian/syukur beli
    229: 'praise',    # "lagi dan lagi tamunya dokter tirta wkwkwk..." – pujian antusias
    230: 'complaint', # "Ragebait adalah eno, eno adalah ragebait" – kritik/labeling negatif
    231: 'suggestion',# "fomo itu akan naik dan redup dengan sendirinya..." – saran hidup/filosofi
    232: 'complaint', # "13 54 yg tabah ya staff nya, emang agak lain..." – keluhan perilaku bos
    233: 'complaint', # "senjata utama 30mm high explosive atau fpsfds 4 57 36" – noise/tidak relevan → complaint
    234: 'praise',    # "Aku dapat sejuta poco m3 6 128 hp dus" – bangga/positif
    235: 'suggestion',# "koleb sama praz teguh dong" – request kolaborasi
    236: 'complaint', # "kalau gw toph bang" – komentar tidak relevan/cuek
    237: 'complaint', # "Selama Pemerintah berbisnis dengan Rakyatnya..." – kritik sistem
    238: 'suggestion',# "oi tod, bahas hero baru marcel dongs" – request konten
    239: 'complaint', # "Bentar lagi ngarit cari rumput jdi tren mahal" – sarkasme/ironi negatif
    240: 'complaint', # "Aku mending gak beli hp yang mahal Setiap tahun..." – keluhan siklus upgrade
    241: 'suggestion',# "setujuu plis deathnote" – request konten/setuju
    242: 'complaint', # "MBG KAN PROYEK PRESIDEN BAGI2 REJEKI PD PENDUKUNGNYA..." – kritik proyek
    243: 'complaint', # "0 46 heh tangan nya" – komentar negatif/ejekan fisik
    244: 'suggestion',# "Yg masih jadi pr adalah pemain lokal kita..." – saran/masukan untuk PSSI
    245: 'suggestion',# "dan jg utamanya tidak untuk game kak..." – saran penggunaan produk
    246: 'praise',    # "Saya sudah bersepeda sejak 2003 ketika SMP..." – cerita inspiratif/pujian diri
    247: 'complaint', # "lu berarti ga ngikutin 2 2 nya dari dulu..." – koreksi/kritik
    248: 'suggestion',# "next bahas Korra bang" – request konten
    249: 'complaint', # "Apa tdk ada laporan dari org kepercayaan prabow0..." – pertanyaan retoris kritis
    250: 'complaint', # "Gibran kudu ambil en lulus Kejar Paket B dan C..." – kritik/sindiran
    251: 'suggestion',# "Bg coba review HP nubia neo 3 5g" – request review
    252: 'praise',    # "gara2 nonton podcast 3,5 jam ini gw jdi rewatch AOT njir" – pujian konten
    253: 'praise',    # "ini si ABSOLUTE REVIEW gokss banget pembahasan dan editingnyaa" – pujian
    254: 'complaint', # "Di Banjarmasin nasi lauk 1 oseng mie sayur 1 15ribu" – info harga (konteks: keluhan mahal)
    255: 'suggestion',# "2 jutaan prefer Infinix hot 60 pro second" – rekomendasi hp
    256: 'praise',    # "Akhirnya pertanyaan terbesar podcast sebelumnya terjawab..." – pujian konten
    257: 'complaint', # "Cuma 2 kapal tanker dibelokkan sdh goyang..." – analisis kritis/keluhan
    258: 'complaint', # "Toko gunung agung janggal sih" – komentar negatif
    259: 'complaint', # "karena lu berpikir ga mungkin Timothy ngasih rekomendasi..." – koreksi logika/kritik
    260: 'praise',    # "kayanya kalo bukan karena ngejar target, dr tirta ga dipertemukan..." – pujian
    261: 'suggestion',# "pake baju buaya BG..." – saran kostum/konten
    262: 'complaint', # "LAHAN AGENT BUAT NYARI CUAN !!!" – spam/noise → complaint
    263: 'complaint', # "Terjebak menjadi manusia yg haus validasi" – kritik/opini negatif
    264: 'praise',    # "baru beli 3 hari lalu bang skyworth f24 ,aslii dibandingin brand yg sebelah..." – pujian produk
    265: 'complaint', # "Nonton ini sehari 1 jam jadi 5 harian pasti nonton nya." – sarkasme/noise
    266: 'praise',    # "dapet f7 ultra 12 256gb di harga 6.3jt pas poco campaign event" – bangga/pujian deal
    267: 'praise',    # "Terima kasih banyak Tanboykun sudah membuka mata netizen..." – pujian
    268: 'praise',    # "Ini siihh.. ngalahin jogja" – pujian
    269: 'complaint', # "Duh, lutut gw sering kebanting kalau main voli" – keluhan cedera
    270: 'suggestion',# "kak Regi ada juga ni yang baru di Roblox..." – request konten/info
    271: 'complaint', # "Pastinya dia benar2 lari dari kenyataan..." – opini negatif/kritik
    272: 'question',  # "Asalam mualaikum kk, mohon kk saya butuh hp kk..." – request/pertanyaan
    273: 'complaint', # "Singapur menyalahkan Indonesia atas asap karhutla..." – keluhan/kritik diplomasi
    274: 'complaint', # "Di jakarta mungkin 40an... Makan di warteg aja pake telor..." – keluhan harga mahal
    275: 'praise',    # "gemes bgt rexx! huhu ngikutin dr AOC..." – pujian perkembangan seseorang
    276: 'complaint', # "di kota gw harganya 1,7, jadinya barusan ambil lenovo 24..." – keluhan harga monitor
    277: 'complaint', # "Masi mending lu bang gua kalo install ulang mi kocok..." – keluhan Windows/hardware
    278: 'praise',    # "KING KING KING KING KING ALOOOOYYYYY ...." – pujian
    279: 'complaint', # "Yg paling aneh, sty di ganti, tp calon pengganti..." – keluhan pergantian pelatih
    280: 'complaint', # "Gimna mau adil sistem hukum dan peradilan Indonesia..." – keluhan sistem hukum
    281: 'suggestion',# "Dok, saya mau tanya tentang BADMINTON..." – request pembahasan topik
    282: 'complaint', # "Kerabat dekat itu biasanya yg masih sepupuan..." – koreksi/komentar
    283: 'praise',    # "Panasss mulai menit ke 45 wkwkwkwkk" – antusias/pujian konten
    284: 'complaint', # "yg berisik itu yg ga ngerti bola..." – kritik/membela diri
    285: 'suggestion',# "iya mending sendiri aja daripada lu nyinyir outfit orang..." – saran/setuju
    286: 'suggestion',# "harusnya pram dan eno jangan sampai hilang salah satu..." – saran editorial
    287: 'suggestion',# "Perbaiki kualitas produknya trus kasih" – saran produk
    288: 'complaint', # "Ringgo adalah Ringgo di film Jomblo 2005" – koreksi/komentar
    289: 'suggestion',# "Gagal pildun ganti ajh ketua pssi..." – saran ganti ketua
    290: 'complaint', # "16 45 Sejak pagi buka HP..." – pola negatif/noise
    291: 'praise',    # "Ini baru pencinta timnas,sangat pro dengan kesuksesan timnas..." – pujian
    292: 'praise',    # "Gue pernah lagi..pas start 5K kentut melecussss" – humor/hiburan positif
    293: 'complaint', # "Kayaknya nama lagi sering dibahas" – komentar biasa/negatif ringan
    294: 'suggestion',# "Bikin segment 2x seminggu cocok nih Radit Tanya Dr. Tirta" – saran program
    295: 'praise',    # "Ciwi2nya ucul2 semuaa itu AI ngena banget sih di gue" – pujian AI/konten
    296: 'praise',    # "menurut aku yang tahun pertama rilis dan tahun ke 2 nya..." – pujian konten/vibes
    297: 'complaint', # "Udah nga kayak dulu. Sekarang kayak TAI lu Rocky" – kritik keras
    298: 'suggestion',# "Main ke senggol Gianyar bg" – rekomendasi tempat
    299: 'suggestion',# "Ga bakal beli laptop gwa kalo bang kutang belum buat tutorial inul!!!" – request tutorial
}

# Apply labels
sampled['label_original'] = sampled['kategori_komentar']
sampled['label_gold'] = sampled.index.map(manual_labels)

# Check coverage
missing = [i for i in sampled.index if i not in manual_labels]
if missing:
    print(f"WARNING: {len(missing)} labels missing: {missing}")
else:
    print(f"All {len(sampled)} labels assigned!")

# Stats
print("\n=== GOLD LABEL DISTRIBUTION ===")
print(sampled['label_gold'].value_counts())

print("\n=== ORIGINAL vs GOLD CHANGES ===")
changed = sampled[sampled['label_original'] != sampled['label_gold']]
print(f"Changed: {len(changed)} out of {len(sampled)}")
for _, row in changed.head(20).iterrows():
    print(f"  [{row.name}] {row['label_original']} -> {row['label_gold']}: {row['komentar_bersih'][:60]}")

# Save
out = sampled[['komentar_raw', 'komentar_bersih', 'label_gold']].copy()
out.columns = ['komentar_raw', 'komentar_bersih', 'kategori_komentar']
out.to_csv('Dataset/gold_standard_testset.csv', index=False, encoding='utf-8')
print(f"\n[✓] Saved Dataset/gold_standard_testset.csv ({len(out)} rows)")
