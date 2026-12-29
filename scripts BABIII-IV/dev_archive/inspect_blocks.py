import json, re

with open('scripts/captured_analytics_raw.json', 'r', encoding='utf-8') as f:
    raw = json.load(f)

# Sort keys
keys = sorted([int(k) for k in raw.keys()])

# Find all blocks of contiguous lines
blocks = []
start = keys[0]
prev = keys[0]
for k in keys[1:]:
    if k == prev + 1:
        prev = k
    else:
        blocks.append((start, prev))
        start = k
        prev = k
blocks.append((start, prev))

print(f"Total blocks: {len(blocks)}")
for b in blocks:
    print(f"Block: lines {b[0]} to {b[1]} ({b[1]-b[0]+1} lines)")
    print("   Start:", raw[str(b[0])][:60])
    print("   End:  ", raw[str(b[1])][:60])
