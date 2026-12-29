with open('scripts/patch_analytics.py', 'r', encoding='utf-8') as f:
    c = f.read()
print("patch_analytics.py len:", len(c))
print(c[:1000])
print("...")
print(c[-1000:])
