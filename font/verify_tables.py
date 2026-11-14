import struct, os, glob
from bof_lib import IncDoc

SRC = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
rom = open(SRC, 'rb').read()

TABLES = [
    ('story.inc', 0x188F4C, 0x19FAE8, 1792),
    ('fullscreen_cutscenes.inc', 0x211814, 0x211DD4, 21),
    ('enemy_names.inc', 0x211E4C, 0x2121B4, 129),
    ('spell_descriptions.inc', 0x2123B4, 0x212AA4, 89),
    ('location_names.inc', 0x212C04, 0x212E4C, 65),
    ('item_names.inc', 0x212F4C, 0x213268, 130),
    ('weapon_names.inc', 0x213468, 0x213708, 97),
    ('defensive_item_names.inc', 0x213888, 0x213C88, 143),
    ('city_names.inc', 0x213EC0, 0x213F74, 32),
    ('magic_names.inc', 0x213FE8, 0x2141A0, 81),
]

for fname, text_start, table_start, count in TABLES:
    path = os.path.join('C:/Users/reva4/Desktop/Arabic_BOF_Project', fname)
    doc = IncDoc(path)
    entries = [e for e in doc.entries if e.label and e.label.startswith('gUnknown_08')]
    
    # Read original pointers from ROM
    rom_ptrs = []
    for i in range(count):
        p = struct.unpack('<I', rom[table_start + i*4 : table_start + (i+1)*4])[0]
        rom_ptrs.append(p)
    
    print(f'{fname:25s}: doc entries={len(entries):4d}, table ptrs={count:4d}, first ptr={hex(rom_ptrs[0])}')
