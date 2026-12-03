import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

csv_text = """komentar,user
Gila gameplay dan mekanik lu keren banget beneran dewa parah,@gamer1
Hp ini cepet panas baterai boros banget kamera burik parah,@reviewer
Spill harga per porsi dan lokasi warungnya buka jam berapa ya min?,@foodies
Sebaiknya pemerintah evaluasi kembali kebijakan kenaikan tarif pajak,@warga
Terima kasih ya bbm makin meroket bener-bener mantap bikin rakyat puasa tiap hari,@netizen
"""

res = client.post('/api/analyze', json={
    'models': ['lexicon', 'naive_bayes', 'svm', 'indobert'],
    'csv_data': csv_text,
    'limit': 10
})

print('Status:', res.status_code)
data = res.json()
print('Total analyzed:', data.get('total_analyzed'))
for r in data.get('results', []):
    c_pct = r['confidence'] * 100 if r['confidence'] <= 1 else r['confidence']
    print('---')
    print('Text:', r['raw_text'])
    print('Top-level:', r.get('model'), '->', r['category'], f'{c_pct:.1f}%')
    for m, p in r.get('predictions', {}).items():
        p_pct = p['confidence'] * 100 if p['confidence'] <= 1 else p['confidence']
        print(f"   [{m}]: {p['category']} ({p_pct:.1f}%)")
