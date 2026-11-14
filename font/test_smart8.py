import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import _render16, CP2CODE

def smart_render8(cp):
    g16 = _render16(cp)
    if not g16: return None
    
    # Target 8 rows
    # Each row is an 8-char string of '.' and '#'
    def or_rows(*row_indices):
        res = list('........')
        for idx in row_indices:
            if 0 <= idx < 16:
                for col in range(8):
                    if g16[idx][col] == '#':
                        res[col] = '#'
        return ''.join(res)

    r8 = [
        or_rows(0, 1, 2, 3, 4), # Row 0: high dots (ث top dot, ش, ف, ق, hamza)
        or_rows(5, 6),          # Row 1: standard upper dots (ت, ن, خ, غ)
        or_rows(7),             # Row 2: top of letter body
        or_rows(8),             # Row 3: mid letter body
        or_rows(9),             # Row 4: lower letter body
        or_rows(10),            # Row 5: BASELINE (strictly row 10 to ensure 100% connection!)
        or_rows(11, 12, 13),    # Row 6: lower dots (ب, ي, ج) & upper descender
        or_rows(14, 15)         # Row 7: deep descender tails
    ]
    return r8

test_cps = [
    (0xFE91, 'ب_ini'), (0xFE97, 'ت_ini'), (0xFE9B, 'ث_ini'), (0xFE99, 'ث_iso'),
    (0xFE9F, 'ج_ini'), (0xFECF, 'غ_ini'), (0xFED3, 'ف_ini'), (0xFED7, 'ق_ini'),
    (0xFEE7, 'ن_ini'), (0xFEF3, 'ي_ini'), (0xFEAE, 'ر_fin'), (0xFEEE, 'و_fin'),
    (0xFEFB, 'لا_iso')
]

for cp, name in test_cps:
    print(f'=== {name} (8x8) ===')
    r8 = smart_render8(cp)
    for y, r in enumerate(r8):
        print(f'{y}: {r}')
