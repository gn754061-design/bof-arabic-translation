import os, glob, re

for inc in sorted(glob.glob('C:/Users/reva4/Desktop/Arabic_BOF_Project/*.inc')):
    if ' (1)' in inc or inc.endswith('arabic_story.inc'): continue
    with open(inc, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()
    words = re.findall(r'\.word\s+(gUnknown_[0-9A-Fa-f]{8}|0)', text)
    print(f'{os.path.basename(inc):26s}: {len(words)} .word entries found')
