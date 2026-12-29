with open('scripts/patch_pdf_word_style.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
print("Length of patch_pdf_word_style.py:", len(text))
for m in re.finditer(r'(?:def|function|id=[\'\"]([^\'\"]+)[\'\"])', text):
    print(m.group(0))
