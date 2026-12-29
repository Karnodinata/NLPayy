import os, re

search_terms = ['KOMPARASI MATRIKS BENCHMARK', 'DASHBOARD ANALITIKA SENTIMEN', 'RETRAINING FORGE', 'HITL Queue']

for root, dirs, files in os.walk('.'):
    if '.git' in root or '__pycache__' in root or 'node_modules' in root:
        continue
    for f in files:
        if f in ['analytics.html', 'admin.html']: continue
        p = os.path.join(root, f)
        try:
            with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                txt = fp.read()
                for term in search_terms:
                    if term.lower() in txt.lower():
                        print(f"Found '{term}' in {p} (size {len(txt)})")
        except:
            pass
