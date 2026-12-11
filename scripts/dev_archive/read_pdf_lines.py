with open('scripts/patch_pdf_word_style.py', 'r', encoding='utf-8') as f:
    lines = [f.readline() for _ in range(120)]
print("".join(lines[:60]))
print("...")
print("".join(lines[60:120]))
