import pandas as pd

df = pd.read_csv('Dataset/dataset_ekonomi_keuangan_raw.csv')
ferry = df[df['video_id'] == 'XVKUXi--rG8']
print(f"Ferry video total: {len(ferry)} comments")
print("\nSample 15 comments from Ferry video:")
for i, r in ferry.head(15).iterrows():
    print(f"- {str(r['raw_text']).replace(chr(10), ' ')[:100]}")

