import os, glob, struct
from bof_lib import IncDoc

SRC = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
rom = open(SRC, 'rb').read()

inc_files = glob.glob('C:/Users/reva4/Desktop/Arabic_BOF_Project/*.inc')

for inc in sorted(inc_files):
    if ' (1)' in inc or inc.endswith(('arabic_story.inc', 'story.inc')): continue
    doc = IncDoc(inc)
    # Find first entry label
    for e in doc.entries:
        if e.label and e.label.startswith('gUnknown_08'):
            addr = int(e.label.replace('gUnknown_08', ''), 16)
            # search for pointer to this addr in ROM
            target = struct.pack('<I', 0x08000000 + addr)
            ptrs = []
            pos = 0
            while True:
                p = rom.find(target, pos)
                if p == -1: break
                ptrs.append(p)
                pos = p + 1
            print(f'{os.path.basename(inc):28s}: first entry @{hex(addr)}, pointers at: {[hex(p) for p in ptrs]}')
            break
