import sys, re
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc
import build_rom_arabic_v8 as b8

def encode_full_entry_fixed(entry_text, is_story=False):
    has_end = '{END}' in entry_text
    entry_text = entry_text.replace('{END}', '')
    entry_text = entry_text.replace('\\n', ' ').replace('\n', ' ')
    entry_text = re.sub(r'(\{0xF7\})+', '...', entry_text)
    entry_text = entry_text.replace('\\"', '"').replace('\\', '')
    entry_text = entry_text.replace('\u0640', '')
    entry_text = entry_text.replace('他知道', 'يعلم').replace('不会让', 'لن تدع')
    
    for old, new in b8.TERMS:
        entry_text = entry_text.replace(old, new)
        
    if is_story:
        entry_text = b8.flow_wrap_dialogue(entry_text, max_chars=24, max_lines_per_page=3)

    pages = entry_text.split('{NEW}')
    out = bytearray()
    for p_idx, page in enumerate(pages):
        lines = [ln.strip() for ln in page.split('\n') if ln.strip()]
        for l_idx, line in enumerate(lines):
            out.extend(b8.encode_line(line))
            if l_idx < len(lines) - 1:
                out.append(0x03)
        if p_idx < len(pages) - 1:
            out.append(0x09)
            
    if has_end or is_story:
        out.append(0x00)
    return bytes(out)

doc = IncDoc(r'C:\Users\reva4\Desktop\Arabic_BOF_Project\story.inc')
bad_starts = 0
zero_middles = 0
total = 0
for e in doc.entries:
    if not e.label or not e.label.startswith('gUnknown_08'):
        continue
    total += 1
    txt = ''.join(line[3] for line in e.lines)
    enc = encode_full_entry_fixed(txt, is_story=True)
    if enc.startswith(b'\x00') and len(enc) > 1:
        bad_starts += 1
    if b'\x00' in enc[:-1]:
        zero_middles += 1

print(f'Total: {total}, Bad starts: {bad_starts}, Null bytes in middle: {zero_middles}')
