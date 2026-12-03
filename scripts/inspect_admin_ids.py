with open('scripts/patch_admin_full.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find("new_script = '''")
script = text[idx+16:]
end_idx = script.find("'''")
if end_idx >= 0:
    script = script[:end_idx]

print("Script length:", len(script))

# Let's inspect all DOM element IDs referenced in the script
import re
ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", script))
selectors = set(re.findall(r"querySelector\(['\"]([^'\"]+)['\"]\)", script))
print("IDs referenced in admin script:", sorted(list(ids)))
print("Selectors referenced:", sorted(list(selectors)))
