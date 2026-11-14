import os, glob, re, sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc
from calc_story_size import encode_full_entry

SRC = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
rom = open(SRC, 'rb').read()

inc_files = glob.glob('C:/Users/reva4/Desktop/Arabic_BOF_Project/*.inc')

for inc in sorted(inc_files):
    if ' (1)' in inc or inc.endswith(('arabic_story.inc', 'story.inc')): continue
    doc = IncDoc(inc)
    failed = 0
    total_len = 0
    for e in doc.entries:
        if not e.label or not e.label.startswith('gUnknown_08'): continue
        txt = ''.join(line[3] for line in e.lines)
        txt = txt.replace('\u0640', '').replace('\\"', '"').replace('\\\\', '\\')
        try:
            enc = encode_full_entry(txt)
            total_len += len(enc)
        except Exception as ex:
            failed += 1
            if failed <= 3:
                print(f'Fail in {os.path.basename(inc)} on {e.label}: {ex} (txt: {txt})')
    print(f'{os.path.basename(inc):30s}: {len(doc.entries):4d} entries, {total_len:5d} bytes, {failed} fails')
