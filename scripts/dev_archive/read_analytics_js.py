with open('scripts/patch_analytics.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r"analytics_js = '''(.*?)'''", text, re.DOTALL)
if m:
    lines = m.group(1).strip().split('\n')
    print('First 15 lines of analytics_js:')
    for l in lines[:15]:
        print(' ', l)
    print('Last 10 lines of analytics_js:')
    for l in lines[-10:]:
        print(' ', l)
