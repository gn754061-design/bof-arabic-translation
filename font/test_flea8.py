import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from test_smart8 import smart_render8
from ar_glyphs_v6 import CP2CODE

# Get cp for each code
CODE2CP = {v: k for k, v in CP2CODE.items()}

# برغوث: ث (0xDA), و (0x8F), غ (0xDF), ر (0x8D), ب (0x9D)
codes = [0xDA, 0x8F, 0xDF, 0x8D, 0x9D]
glyphs = [smart_render8(CODE2CP[c]) for c in codes]

print('=== برغوث (Flea) in 8x8 on screen (Left to Right) ===')
for y in range(8):
    row = ''
    for g in glyphs:
        row += g[y] + ' '
    print(row)
