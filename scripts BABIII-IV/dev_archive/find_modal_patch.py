with open('scripts/patch_analytics.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'hitl-modal', text)]
for m in matches:
    print(text[m-50:m+200])
    print('---')
