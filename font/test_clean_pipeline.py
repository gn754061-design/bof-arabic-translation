import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\reva4\Desktop\Arabic_BOF_Project')
from bof_lib import IncDoc
from ar_glyphs_v6 import shape_line, CP2CODE
from build_rom_arabic_v8 import TERMS, TOKEN_MAP

CODE2NAME = {v: chr(k) for k, v in CP2CODE.items()}

def decode_bytes_to_ar(b_arr):
    res = ''
    for b in b_arr:
        if b == 2: res += ' '
        elif b in CODE2NAME: res += CODE2NAME[b]
        elif b == 0x46: res += '؟'
        elif b == 0x45: res += '!'
        elif b == 0x63: res += '،'
        elif b == 0x64: res += ':'
        else: res += f'[{hex(b)}]'
    return ''.join(reversed(res))

def clean_wrap_dialogue(text, max_chars=21, max_lines_per_page=3):
    pages = text.split('{NEW}')
    all_pages = []
    
    for page in pages:
        raw_lines = [l.strip() for l in page.split('\n') if l.strip()]
        wrapped_lines = []
        for rl in raw_lines:
            clean = re.sub(r'\{[^{}]+\}', '', rl)
            if len(clean) <= max_chars:
                wrapped_lines.append(rl)
            else:
                words = rl.split(' ')
                cur = []
                cur_len = 0
                for w in words:
                    w_clean = re.sub(r'\{[^{}]+\}', '', w)
                    space = 1 if cur else 0
                    if cur_len + space + len(w_clean) <= max_chars:
                        cur.append(w)
                        cur_len += space + len(w_clean)
                    else:
                        if cur:
                            wrapped_lines.append(' '.join(cur))
                        cur = [w]
                        cur_len = len(w_clean)
                if cur:
                    wrapped_lines.append(' '.join(cur))
        
        for i in range(0, len(wrapped_lines), max_lines_per_page):
            chunk = wrapped_lines[i:i+max_lines_per_page]
            all_pages.append('\n'.join(chunk))
            
    return '{NEW}'.join(all_pages)

def encode_text_run(run):
    if not run: return b''
    lines = [ln.strip() for ln in run.split('\n') if ln.strip()]
    if not lines: return b''
    encoded_lines = [bytes(reversed(shape_line(ln))) for ln in lines]
    return b'\x03'.join(encoded_lines)

def encode_full_entry(entry_text, is_story=False):
    # Normalize newlines and escapes
    entry_text = entry_text.replace('\\n', '\n')
    entry_text = entry_text.replace('\\"', '"').replace('\\', '')
    entry_text = entry_text.replace('\u0640', '')
    entry_text = entry_text.replace('他知道', 'يعلم').replace('不会让', 'لن تدع')
    
    for old, new in TERMS:
        entry_text = entry_text.replace(old, new)
        
    if is_story:
        entry_text = clean_wrap_dialogue(entry_text, max_chars=21, max_lines_per_page=3)

    parts = re.split(r'(\{[^{}]+\})', entry_text)
    out = bytearray()
    for p in parts:
        if not p: continue
        if p.startswith('{') and p.endswith('}'):
            token = p[1:-1].strip()
            t_parts = token.split()
            base_t = t_parts[0]
            if base_t in TOKEN_MAP:
                out.extend(TOKEN_MAP[base_t])
                for arg in t_parts[1:]:
                    if arg.startswith('0x'): out.append(int(arg, 16))
                    elif arg.isdigit(): out.append(int(arg))
            elif base_t.startswith('0x'):
                out.append(int(base_t, 16))
            elif len(base_t) == 2:
                try: out.append(int(base_t, 16))
                except: pass
        else:
            enc_run = encode_text_run(p)
            if enc_run:
                out.extend(enc_run)
    return bytes(out)

doc = IncDoc(r'C:\Users\reva4\Desktop\Arabic_BOF_Project\story.inc')
entries = {e.label: ''.join(l[3] for l in e.lines) for e in doc.entries if e.label}

test_keys = [
    'gUnknown_08188FBA', # Screenshot 1
    'gUnknown_0818904A', # Screenshot 2
    'gUnknown_08189096', # Screenshot 3
    'gUnknown_08189108', # Screenshot 5
    'gUnknown_0818923A', # Screenshot 4
    'gUnknown_081894A1', # Screenshot 3 in previous batch
    'gUnknown_0818C4BB', # Screenshot 5 in previous batch
]
for k in test_keys:
    print(f'=== {k} ===')
    enc = encode_full_entry(entries[k], is_story=True)
    pages = enc.split(b'\x09')
    for p_idx, p in enumerate(pages):
        lines = p.split(b'\x03')
        print(f'  Page {p_idx+1}: ({len(lines)} lines)')
        for l_idx, l in enumerate(lines):
            decoded = decode_bytes_to_ar(l)
            print(f'    L{l_idx+1} (bytes={len(l)}): {decoded}')
