import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from test_smart8 import smart_render8
from ar_glyphs_v6 import CP2CODE

CODE2CP = {v: k for k, v in CP2CODE.items()}

# بولا: لا (0xF5), و (0x8F), ب (0x9D)
codes = [0xF5, 0x8F, 0x9D]
glyphs = [smart_render8(CODE2CP[c]) for c in codes]

print('=== بولا (Bull) in 8x8 on screen (Left to Right) ===')
for y in range(8):
    row = ''
    for g in glyphs:
        row += g[y] + ' '
    print(row)
