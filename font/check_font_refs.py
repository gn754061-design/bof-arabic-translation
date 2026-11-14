import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
orig = open(r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba', 'rb').read()

# Let's search where SMALL font (0x2F5AA0) or 0x082F5AA0 is referenced in the ROM
import struct
for base in [0x082F5AA0, 0x082F76A0, 0x083016A0]:
    b = struct.pack('<I', base)
    pos = 0
    matches = []
    while True:
        p = orig.find(b, pos)
        if p == -1: break
        matches.append(hex(p))
        pos = p + 1
    print(f'Font base {hex(base)} referenced at: {matches}')
