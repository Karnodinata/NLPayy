import pandas as pd
df = pd.read_csv('Dataset/dataset_politik_kebijakan_labeled.csv')
print('=== Evidence breakdown ===')
print(df['evidence'].value_counts().head(25))
print()
med = df[df['evidence']=='medium_ambiguous_complaint']
print(f'Medium complaint total: {len(med)}')
print('Sample 10:')
for _, r in med.head(10).iterrows():
    words = len(str(r['komentar_bersih']).split())
    print(f'  [{words} kata] {str(r["komentar_raw"])[:100]}')
print()
sh = df[df['evidence']=='short_ambiguous_complaint']
print(f'Short complaint total: {len(sh)}')
print('Sample 10:')
for _, r in sh.head(10).iterrows():
    words = len(str(r['komentar_bersih']).split())
    print(f'  [{words} kata] {str(r["komentar_raw"])[:100]}')
print()
lg = df[df['evidence']=='long_discourse_suggestion']
print(f'Long discourse suggestion total: {len(lg)}')
print('Sample 10:')
for _, r in lg.head(10).iterrows():
    words = len(str(r['komentar_bersih']).split())
    print(f'  [{words} kata] {str(r["komentar_raw"])[:100]}')

