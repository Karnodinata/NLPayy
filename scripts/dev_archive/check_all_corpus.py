import pandas as pd

files = [
    ('1. Politik & Kebijakan', 'Dataset/dataset_politik_kebijakan_clean.csv'),
    ('2. Ekonomi & Keuangan', 'Dataset/dataset_ekonomi_keuangan_clean.csv'),
    ('3. Teknologi & Gadget', 'Dataset/dataset_gadget_teknologi_clean.csv'),
    ('4. Gaming & Esports', 'Dataset/dataset_gaming_esports_clean.csv'),
    ('5. Kuliner & Makanan', 'Dataset/dataset_kuliner_makanan_clean.csv'),
    ('6. Pop Culture & Entertainment', 'Dataset/dataset_popculture_entertainment_clean.csv'),
    ('7. Olahraga & Kebugaran', 'Dataset/dataset_olahraga_kebugaran_clean.csv'),
]

total = 0
print("=" * 55)
print(f"{'No. Domain':<32} | {'Jumlah Baris':>15}")
print("=" * 55)
for name, p in files:
    df = pd.read_csv(p)
    print(f"{name:<32} | {len(df):>15,}")
    total += len(df)
print("-" * 55)
print(f"{'GRAND TOTAL MULTI-DOMAIN':<32} | {total:>15,}")
print("=" * 55)
