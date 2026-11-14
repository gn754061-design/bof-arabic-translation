import sys, re
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc
from ar_glyphs_v6 import shape_line

TOKEN_MAP = {
    'END': b'\x00', 'NEW': b'\x09', 'COLOR': b'\x04', 'PLAYER': b'\x05',
    'NAME': b'\x06', 'CODE7': b'\x07', 'CODE8': b'\x08', 'STRING': b'\x0A',
    'ITEM': b'\x0B', 'WEAPON': b'\x0C', 'DEFENSE': b'\x0D', 'KANJI': b'\x01',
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
                try: out.append(int(token, 16))
                except: pass
        else:
            p = p.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')
            out.extend(encode_text_run(p))
    return bytes(out)

doc = IncDoc('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc')
total_bytes = 0
failed = 0
for e in doc.entries:
    if not e.label or not e.label.startswith('gUnknown_08'): continue
    txt = ''.join(line[3] for line in e.lines)
    txt = txt.replace('\u0640', '')
    txt = txt.replace('他知道', 'يعلم')
    txt = txt.replace('不会让', 'لن تدع')
    txt = txt.replace('\\"', '"').replace('\\\\', '\\')
    try:
        enc = encode_full_entry(txt)
        total_bytes += len(enc)
    except Exception as ex:
        failed += 1
        if failed <= 10:
            print(f'Fail on {e.label}: {ex} (text: {txt[:40]})')

print(f'Total encoded bytes of story: {total_bytes} bytes (failed: {failed})')
available_space = 0x19FAE8 - 0x188F4C
print(f'Available space before pointer table: {available_space} bytes')
print(f'Difference: {available_space - total_bytes} bytes')
