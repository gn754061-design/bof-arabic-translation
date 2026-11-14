import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import ART16, ART8, CP2CODE

# Let's inspect where the baseline and dots are in ART16
for cp, code in list(CP2CODE.items())[:30]:
    g16 = ART16[code]
    g8 = ART8[code]
    # Check if there are pixels in rows 12..15 of g16
    has_bot = any('#' in g16[y] for y in range(12, 16))
    if has_bot:
        import unicodedata
        name = unicodedata.name(chr(cp))
        print(f'{hex(cp)} ({name}) has pixels in rows 12..15! (Lost in 8x8 font!)')
