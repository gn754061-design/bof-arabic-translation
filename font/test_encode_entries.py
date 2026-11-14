import os, glob, re, sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc
from ar_glyphs_v6 import shape_line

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
    """Encode Arabic/mixed text run in visual RTL order."""
    if not run:
        return b''
    # Split run by newline \n
    lines = run.split('\n')
    encoded_lines = []
    for ln in lines:
        if ln:
            encoded_lines.append(bytes(reversed(shape_line(ln))))
        else:
            encoded_lines.append(b'')
    return b'\x03'.join(encoded_lines)

def encode_full_entry(entry_text):
    """Split by markers {..} and encode."""
    parts = re.split(r'(\{[^{}]+\})', entry_text)
    out = bytearray()
    for p in parts:
        if not p:
            continue
        if p.startswith('{') and p.endswith('}'):
            token = p[1:-1]
            if token in TOKEN_MAP:
                out.extend(TOKEN_MAP[token])
            elif token.startswith('0x'):
                out.append(int(token, 16))
            else:
                # Could be a parameter or unknown token
                print(f'Warning: unknown token {p}')
        else:
            # Unescape standard escapes if any
            p = p.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')
            out.extend(encode_text_run(p))
    return bytes(out)

# Test on entry 1 of story.inc
doc = IncDoc('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc')
for e in doc.entries[:5]:
    txt = ''.join(line[3] for line in e.lines)
    enc = encode_full_entry(txt)
    addr = int(e.label.replace('gUnknown_', ''), 16) - 0x08000000
    print(f'{e.label} (@{hex(addr)}): {len(enc)} bytes | text: {txt[:40]}...')
