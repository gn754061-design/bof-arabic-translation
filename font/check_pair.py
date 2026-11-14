import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import ART16, ART8

def print_glyphs(codes, font_dict, height):
    for y in range(height):
        row = ''
        for c in codes:
            row += font_dict[c][y] + ' '
        print(row)

print('=== 8x16 for [0xF5, 0x8F, 0x9D] (لا و بـ) ===')
# Left is 0xF5, middle is 0x8F, right is 0x9D
print_glyphs([0xF5, 0x8F, 0x9D], ART16, 16)

print('=== 8x8 for [0xF5, 0x8F, 0x9D] (لا و بـ) ===')
print_glyphs([0xF5, 0x8F, 0x9D], ART8, 8)
