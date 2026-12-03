import pandas as pd

df = pd.read_csv('Dataset/dataset_kuliner_makanan_labeled.csv')
print('=== TOP 25 EVIDENCE TAGS ===')
print(df['evidence'].value_counts().head(25))
print()

print('=== SAMPLE PRAISE (medium_appreciation_praise) ===')
med_praise = df[df['evidence'] == 'medium_appreciation_praise']
for _, r in med_praise.head(8).iterrows():
    words = len(str(r['komentar_bersih']).split())
    print(f'[{words}w] {r["komentar_raw"][:90]}')
print()

print('=== SAMPLE COMPLAINT ===')
comp = df[df['kategori_komentar'] == 'complaint']
for _, r in comp.head(8).iterrows():
    print(f'[{r["evidence"]}] {r["komentar_raw"][:90]}')
print()

print('=== SAMPLE SUGGESTION ===')
sugg = df[df['kategori_komentar'] == 'suggestion']
for _, r in sugg.head(8).iterrows():
    print(f'[{r["evidence"]}] {r["komentar_raw"][:90]}')
