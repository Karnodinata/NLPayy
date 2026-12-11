with open('scripts/patch_analytics_features.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
fns = re.findall(r'(?:function|async function)\s+([a-zA-Z0-9_]+)', text)
print("Functions in analytics patch:", fns)
