with open('scripts/patch_admin_full.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("patch_admin_full.py length:", len(text))
# print top-level structure
import re
print("Matches in patch_admin_full:")
for m in re.finditer(r'(content = re\.sub|new_script =|content = content\.replace)', text):
    print(m.group(0), "at pos", m.start())
