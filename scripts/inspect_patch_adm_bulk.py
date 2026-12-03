with open('scripts/patch_admin_bulk_actions.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("patch_admin_bulk_actions.py length:", len(text))
print(text[:1000])
