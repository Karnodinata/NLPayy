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
sampled.index.name = 'id'

# Print untuk labeling manual
for i, row in sampled.iterrows():
    text = row['komentar_bersih'].replace('\n', ' ').replace('\r', ' ')
    print(f"{i}|||{row['kategori_komentar']}|||{text}")
