import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / 'healthcare_ai' / 'pages.py', ROOT / 'app.py']

pattern_replacements = [
    (re.compile(r',\s*use_container_width\s*=\s*True\s*,\s*'), ', '),
    (re.compile(r',\s*use_container_width\s*=\s*True\s*\)'), ')'),
    (re.compile(r'\(\s*use_container_width\s*=\s*True\s*,\s*'), '('),
    (re.compile(r'\s*use_container_width\s*=\s*True\s*,\s*'), ''),
    (re.compile(r',\s*use_container_width\s*=\s*True'), ''),
]

for f in FILES:
    if not f.exists():
        print(f"Skipping missing file: {f}")
        continue
    text = f.read_text(encoding='utf-8')
    orig = text
    for patt, repl in pattern_replacements:
        text = patt.sub(repl, text)
    if text != orig:
        f.write_text(text, encoding='utf-8')
        print(f"Patched: {f}")
    else:
        print(f"No changes: {f}")
print('Done')
