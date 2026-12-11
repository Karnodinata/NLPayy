import re

# Load parts
with open('ingestion.html', 'r', encoding='utf-8') as f:
    ing = f.read()

# Extract head & styles from ingestion.html
head_match = re.search(r'(<!DOCTYPE html>[\s\S]*?<style>[\s\S]*?</style>)', ing)
base_head = head_match.group(1) if head_match else ''

# Replace Title in head
base_head = re.sub(r'<title>.*?</title>', '<title>NLPayy — Dashboard Analitika Sentimen & Intent (Page 2)</title>', base_head)

print("Base head length:", len(base_head))
