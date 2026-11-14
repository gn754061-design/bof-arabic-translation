import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import _render16, _render8

chars = {
    'ب_ini': 0xFE91, 'ت_ini': 0xFE97, 'ث_ini': 0xFE9B,
    'ج_ini': 0xFE9F, 'خ_ini': 0xFEA7, 'غ_ini': 0xFECF,
    'ف_ini': 0xFED3, 'ق_ini': 0xFED7, 'ن_ini': 0xFEE7, 'ي_ini': 0xFEF3,
    'ث_iso': 0xFE99, 'ة_iso': 0xFE93, 'أ_iso': 0xFE83
}

for name, cp in chars.items():
    print(f'=== {name} (0x{cp:X}) ===')
    g16 = _render16(cp)
    for y, r in enumerate(g16):
        print(f'{y:2d}: {r}')
