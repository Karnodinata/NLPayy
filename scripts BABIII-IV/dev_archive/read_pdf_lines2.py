with open('scripts/patch_pdf_word_style.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
print("Total lines in patch_pdf_word_style.py:", len(lines))
print("".join(lines[120:250]))
