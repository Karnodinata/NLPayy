import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

files = [
    ROOT / "Dataset" / "dataset_politik_kebijakan_clean.csv",
    ROOT / "Dataset" / "dataset_ekonomi_keuangan_clean.csv",
    ROOT / "Dataset" / "dataset_gadget_teknologi_clean.csv",
    ROOT / "Dataset" / "dataset_gaming_esports_clean.csv",
    ROOT / "Dataset" / "dataset_kuliner_makanan_clean.csv",
    ROOT / "Dataset" / "dataset_popculture_entertainment_clean.csv",
    ROOT / "Dataset" / "dataset_olahraga_kebugaran_clean.csv",
]

domain_names = [
    "Politik & Kebijakan",
    "Ekonomi & Keuangan",
    "Teknologi & Gadget",
    "Gaming & Esports",
    "Kuliner & Makanan",
    "Pop Culture & Entertainment",
    "Olahraga & Kebugaran",
]

print("Loading datasets...")
dfs = []
for f, name in zip(files, domain_names):
    df = pd.read_csv(f)
    print(f"  {name}: {len(df):,} baris")
    dfs.append(df)

merged = pd.concat(dfs, ignore_index=True)
print(f"\nTotal sebelum dedup: {len(merged):,}")

# Hapus duplikat berdasarkan komentar_bersih
before = len(merged)
merged.drop_duplicates(subset=["komentar_bersih"], inplace=True)
after = len(merged)
print(f"Duplikat dihapus: {before - after:,}")

# Shuffle
merged = merged.sample(frac=1, random_state=42).reset_index(drop=True)

# Simpan
output = ROOT / "Dataset" / "dataset_general_corpus.csv"
merged.to_csv(output, index=False, encoding="utf-8")

print(f"\n{'='*55}")
print(f"TOTAL MERGED: {len(merged):,} baris")
print(f"{'='*55}")
print("\nDistribusi Label:")
dist = merged["kategori_komentar"].value_counts()
for label, count in dist.items():
    pct = count / len(merged) * 100
    print(f"  {label:<12}: {count:>7,} ({pct:.1f}%)")

print(f"\nOutput: {output}")
print("DONE.")
