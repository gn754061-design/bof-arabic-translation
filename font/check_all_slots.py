import os, glob, re, sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc
from ar_glyphs_v6 import shape_line

SRC = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
rom = open(SRC, 'rb').read()

TOKEN_MAP = {
    'END': b'\x00',
    'NEW': b'\x09',
    'COLOR': b'\x04',
    'PLAYER': b'\x05',
    'NAME': b'\x06',
    'CODE7': b'\x07',
    'CODE8': b'\x08',
    'STRING': b'\x0A',
    'ITEM': b'\x0B',
    'WEAPON': b'\x0C',
    'DEFENSE': b'\x0D',
    'KANJI': b'\x01',
}

def encode_text_run(run):
    if not run: return b''
    lines = run.split('\n')
    encoded_lines = []
    for ln in lines:
        if ln:
            encoded_lines.append(bytes(reversed(shape_line(ln))))
        else:
            encoded_lines.append(b'')
    return b'\x03'.join(encoded_lines)

def encode_full_entry(entry_text):
    parts = re.split(r'(\{[^{}]+\})', entry_text)
    out = bytearray()
    for p in parts:
        if not p: continue
        if p.startswith('{') and p.endswith('}'):
            token = p[1:-1]
            if token in TOKEN_MAP:
                out.extend(TOKEN_MAP[token])
            elif token.startswith('0x'):
                out.append(int(token, 16))
            elif token.isalnum() and len(token) == 2:
                try:
                    out.append(int(token, 16))
                except:
                    pass
        else:
            p = p.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')
            out.extend(encode_text_run(p))
    return bytes(out)

inc_files = glob.glob('C:/Users/reva4/Desktop/Arabic_BOF_Project/*.inc')

fits_count = 0
overflow_count = 0
unknown_tokens = set()

all_entries = []
for inc in sorted(inc_files):
    if ' (1)' in inc or inc.endswith('arabic_story.inc'): continue
    doc = IncDoc(inc)
    # Sort entries by address
    file_entries = []
    for e in doc.entries:
        if not e.label or not e.label.startswith('gUnknown_08'):
            continue
        addr = int(e.label.replace('gUnknown_08', ''), 16)
        txt = ''.join(line[3] for line in e.lines)
        file_entries.append((addr, e.label, txt, os.path.basename(inc)))
    file_entries.sort()
    for i, (addr, label, txt, fname) in enumerate(file_entries):
        # determine slot size from ROM or next entry
        if i + 1 < len(file_entries):
            slot_size = file_entries[i+1][0] - addr
        else:
            # find next 0x00 in ROM
            try:
                next_null = rom.index(b'\x00', addr)
                slot_size = next_null - addr + 1
            except:
                slot_size = 64
        enc = encode_full_entry(txt)
        if len(enc) <= slot_size:
            fits_count += 1
        else:
            overflow_count += 1
            if overflow_count <= 10:
                print(f'Overflow in {fname} @{hex(addr)}: len {len(enc)} > slot {slot_size} | {txt[:30]}')

print(f'Done! Total fits: {fits_count}, Overflows: {overflow_count}')
