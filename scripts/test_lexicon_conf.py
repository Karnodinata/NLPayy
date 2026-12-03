import sys
sys.path.insert(0, '.')
from Lexicon.lexicon_classifier import score_comment_lexicon

samples = [
    'oke', 'mantap', 'bagus banget', 'tidak', 'ya', 'haha',
    'wkwk mantap deh', 'kereta api', 'iya dong masa iya lah',
    'udah oke sih', 'lumayan', 'hujan lebat hari ini',
    'Semua sudah berjalan dengan baik terima kasih PT KAI',
    'pelayanan bagus sekali ramah dan tepat waktu',
    'kereta terlambat 2 jam padahal tiket mahal',
    'berapa harga tiket argo bromo ke jakarta?',
]

below_50 = 0
for s in samples:
    res = score_comment_lexicon(s)
    conf = res['confidence']
    flag = '<-- BELOW 50%' if conf < 0.5 else ''
    if conf < 0.5:
        below_50 += 1
    print(f"{conf:.3f}  {res['category']:12s}  {s[:40]} {flag}")

print(f"\nTotal: {len(samples)} | Below 50%: {below_50}")

