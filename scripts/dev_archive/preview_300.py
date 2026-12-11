import pandas as pd

df = pd.read_csv('Dataset/dataset_general_corpus.csv')
df['len'] = df['komentar_bersih'].str.len()
df_filtered = df[(df['len'] >= 15) & (df['len'] <= 300)].copy()
sampled = df_filtered.groupby('kategori_komentar').apply(
    lambda x: x.sample(min(75, len(x)), random_state=42), include_groups=False
).reset_index()

for label in ['complaint', 'praise', 'question', 'suggestion']:
    subset = sampled[sampled['kategori_komentar'] == label]
    print(f"=== {label.upper()} ===")
    for i, (_, row) in enumerate(subset.head(10).iterrows()):
        label_val = row['kategori_komentar']
        text = row['komentar_bersih'][:120]
        print(f" {i+1}. [{label_val}] {text}")
    print()
