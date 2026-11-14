import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import ART16, CP2CODE

row_spans = []
for cp, code in CP2CODE.items():
    g16 = ART16[code]
    active_rows = [y for y, r in enumerate(g16) if '#' in r]
    if active_rows:
        row_spans.append((min(active_rows), max(active_rows), max(active_rows) - min(active_rows) + 1, cp))

print(f'Max total height across all glyphs: {max(s[2] for s in row_spans)}')
tall = [s for s in row_spans if s[2] > 8]
print(f'Glyphs with span > 8 rows: {len(tall)} / {len(row_spans)}')
for s in tall[:15]:
    import unicodedata
    print(f'  0x{s[3]:X} ({unicodedata.name(chr(s[3]))}): rows {s[0]}..{s[1]} (height={s[2]})')
