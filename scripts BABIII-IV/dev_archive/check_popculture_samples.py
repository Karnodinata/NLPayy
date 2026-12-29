import pandas as pd

df = pd.read_csv('Dataset/dataset_popculture_entertainment_labeled.csv')
print('=== TOP 25 EVIDENCE TAGS POP CULTURE ===')
print(df['evidence'].value_counts().head(25))
print()

print('=== SAMPLE MEDIUM DISCOURSE SUGG ===')
sub = df[df['evidence'] == 'medium_discourse_sugg']
for _, r in sub.head(10).iterrows():
    w = len(str(r['komentar_bersih']).split())
    print(f'[{w}w] {r["komentar_raw"][:90]}')
