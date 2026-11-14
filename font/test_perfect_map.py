import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import ISO_ONLY, DUAL, RESHAPER, _PSF_MAP, _render16

ordered_forms = []
seen = set()

def add_cp(cp):
    if cp not in seen and cp in _PSF_MAP:
        seen.add(cp)
        ordered_forms.append(cp)

FREQ = 'الميرونهتبسعفكجشحقدأزطظخصضثغذةىؤئآإء'
for ch in FREQ:
    add_cp(ord(RESHAPER.reshape(ch)[0]))
    if ch in DUAL:
        add_cp(ord(RESHAPER.reshape(ch + 'ب')[0]))
        s = RESHAPER.reshape('ب' + ch + 'ب')
        if len(s) == 3: add_cp(ord(s[1]))
    s = RESHAPER.reshape('ب' + ch)
    if s and s[-1] != ch:
        add_cp(ord(s[-1]))

for t in ('لا', 'لأ', 'لإ', 'لآ'):
    add_cp(ord(RESHAPER.reshape(t)[0]))
    s = RESHAPER.reshape('ب' + t)
    if s: add_cp(ord(s[-1]))

free_codes = [c for c in range(0x7E, 0xFE) if c not in (0xEF, 0xF0)]
cp2code = {cp: free_codes[i] for i, cp in enumerate(ordered_forms)}

print('Forms count:', len(ordered_forms))
print('Codes assigned:', len(cp2code))

test_strings = ['افيق ايها المحارب!', 'اللغة', 'عربي', 'السلام عليكم', 'كيف الحال؟', 'الله أكبر']
for s in test_strings:
    reshaped = RESHAPER.reshape(s)
    unmapped = []
    for ch in reshaped:
        cp = ord(ch)
        if ch in ' !?.,-:;' or cp == 0xFDF2: continue
        if cp not in cp2code:
            unmapped.append((ch, hex(cp)))
    print(f'{s}: unmapped = {unmapped}')
