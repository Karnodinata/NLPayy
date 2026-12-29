with open('scripts/patch_analytics.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('function openCorrectionModal')
if idx >= 0:
    print(text[idx:idx+2500])
