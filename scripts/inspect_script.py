with open('scripts/patch_admin_full.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find("new_script = '''")
script = text[idx+16:]
end_idx = script.find("'''")
if end_idx >= 0:
    script = script[:end_idx]

import re
fns = re.findall(r'(?:function|async function)\s+([a-zA-Z0-9_]+)', script)
print("Functions in admin script:", fns)
