with open('scripts/patch_admin_full.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
print("Length of patch_admin_full.py:", len(text))
# Check if there are other strings or sections
for line in text.split('\n'):
    if line.strip().startswith('content = re.sub') or 'id=' in line:
        print(line[:100])
