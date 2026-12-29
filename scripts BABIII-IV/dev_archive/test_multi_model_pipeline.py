import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

csv_text = """komentar,user
KAI pelayanan sangat bagus dan ramah,@budi
Kereta telat melulu gerbong kotor ac panas rusak payah,@anto
Jadwal keberangkatan argo parahyangan jam berapa ya?,@siti
Saran saya tambah colokan charger di tiap gerbong ekonomi,@doni
"""

res = client.post('/api/analyze', json={
    'models': ['lexicon', 'naive_bayes', 'svm', 'indobert'],
    'csv_data': csv_text,
    'limit': 10
})

print('Status:', res.status_code)
data = res.json()
print('Total analyzed:', data.get('total_analyzed'))
print('Models used:', data.get('models_used'))
print('Active model:', data.get('active_model'))

results = data.get('results', [])
for r in results:
    c_pct = r['confidence'] * 100 if r['confidence'] <= 1 else r['confidence']
    print('---')
    print('Text:', r['raw_text'])
    print('Top-level:', r.get('model'), '->', r['category'], f'{c_pct:.1f}%')
    for m, p in r.get('predictions', {}).items():
        p_pct = p['confidence'] * 100 if p['confidence'] <= 1 else p['confidence']
        print(f"   [{m}]: {p['category']} ({p_pct:.1f}%)")
