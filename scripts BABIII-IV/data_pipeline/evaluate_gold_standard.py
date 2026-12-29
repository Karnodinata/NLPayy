import sys, time
from pathlib import Path
import pandas as pd
from sklearn.metrics import classification_report, accuracy_score, f1_score

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.model_service import classify_text_live_benchmark

print("[*] Memuat Dataset Gold Standard: Dataset/gold_standard_testset.csv...")
df = pd.read_csv('Dataset/gold_standard_testset.csv')
print(f"[*] Total Sampel: {len(df)}")
print("    Distribusi Ground Truth:")
print(df['kategori_komentar'].value_counts())

models = ['lexicon', 'naive_bayes', 'svm', 'indobert']
results = {m: {'preds': [], 'confs': [], 'latencies': []} for m in models}

print("\n[*] Menjalankan inferensi 4 model pada 300 sampel...")

# Warm up
classify_text_live_benchmark("halo selamat pagi")

t_start = time.time()
for idx, row in df.iterrows():
    if (idx + 1) % 50 == 0:
        elapsed = time.time() - t_start
        print(f"    Diproses: {idx + 1}/{len(df)} ({elapsed:.1f} detik)...")
        
    text = row['komentar_raw'] if pd.notna(row['komentar_raw']) else row['komentar_bersih']
    
    # Run live benchmark which runs all 4 models
    res = classify_text_live_benchmark(str(text))
    m_dict = res.get('models', {})
    
    for m in models:
        p_info = m_dict.get(m, {})
        pred_cat = str(p_info.get('category', 'complaint'))
        conf = float(p_info.get('confidence', 0.5))
        if conf <= 1.0:
            conf = conf * 100
        lat = float(p_info.get('latency_ms', 1.0))
        
        results[m]['preds'].append(pred_cat)
        results[m]['confs'].append(conf)
        results[m]['latencies'].append(lat)

y_true = [str(x) for x in df['kategori_komentar'].tolist()]

print("\n" + "="*75)
print(f"{'MODEL':<25} | {'AKURASI':<10} | {'MACRO F1':<10} | {'CONFIDENCE':<12} | {'AVG LATENSI':<10}")
print("="*75)

summary_rows = []
for m in models:
    preds = results[m]['preds']
    acc = accuracy_score(y_true, preds) * 100
    mf1 = f1_score(y_true, preds, average='macro') * 100
    avg_conf = sum(results[m]['confs']) / len(results[m]['confs'])
    avg_lat = sum(results[m]['latencies']) / len(results[m]['latencies'])
    
    summary_rows.append({
        'model': m,
        'accuracy': round(acc, 2),
        'macro_f1': round(mf1, 2),
        'avg_confidence': round(avg_conf, 2),
        'avg_latency_ms': round(avg_lat, 2)
    })
    print(f"{m:<25} | {acc:>8.2f}% | {mf1:>8.2f}% | {avg_conf:>10.2f}% | {avg_lat:>7.2f} ms")

print("="*75)

# Save summary to json
import json
with open('Dataset/gold_benchmark_results.json', 'w', encoding='utf-8') as f:
    json.dump(summary_rows, f, indent=2)
print("\n[✓] Hasil disimpan ke Dataset/gold_benchmark_results.json")

print("\n[+] Detail Classification Report per Model:")
for m in models:
    print(f"\n--- {m.upper()} ---")
    print(classification_report(y_true, results[m]['preds'], digits=4, zero_division=0))
