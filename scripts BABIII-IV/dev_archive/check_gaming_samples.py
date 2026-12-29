import pandas as pd

df = pd.read_csv('Dataset/dataset_gaming_esports_labeled.csv')
print("Total rows:", len(df))
print("\n=== SAMPLE PER CATEGORY ===")
for cat in ['praise', 'complaint', 'suggestion', 'question']:
    sub = df[df['kategori_komentar'] == cat]
    print(f"\n--- {cat.upper()} ({len(sub)} rows) ---")
    for idx, r in sub.head(5).iterrows():
        raw = str(r['komentar_raw']).replace('\n', ' ')[:90]
        ev = r['evidence']
        print(f"  [{ev}] {raw}")
