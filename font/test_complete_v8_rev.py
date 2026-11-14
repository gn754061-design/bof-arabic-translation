import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\reva4\Desktop\Arabic_BOF_Project')
from bof_lib import IncDoc
from ar_glyphs_v6 import shape_line, CP2CODE

CODE2NAME = {v: chr(k) for k, v in CP2CODE.items()}

def decode_bytes_to_ar(b_arr):
    res = ''
    color_on = False
    for b in b_arr:
        if b == 2: res += ' '
        elif b == 4:
            color_on = not color_on
            res += '<RED>' if color_on else '</RED>'
        elif b in CODE2NAME: res += CODE2NAME[b]
        elif b == 0x46: res += '؟'
        elif b == 0x45: res += '!'
        elif b == 0x63: res += '،'
        elif b == 0x64: res += ':'
        else: res += f'[{hex(b)}]'
    return ''.join(reversed(res))

TOKEN_MAP = {
    'END': b'\x00', 'NEW': b'\x09', 'COLOR': b'\x04', 'PLAYER': b'\x05',
    'NAME': b'\x06', 'CODE7': b'\x07', 'CODE8': b'\x08', 'STRING': b'\x0A',
    'ITEM': b'\x0B', 'WEAPON': b'\x0C', 'DEFENSE': b'\x0D', 'KANJI': b'\x01',
    'RYU': b'\x06\x00', 'GILLIAM': b'\x06\x01', 'NINA': b'\x06\x02',
    'BUILDER': b'\x06\x03', 'MANILLO': b'\x06\x04', 'DANC': b'\x06\x05',
    'MOG': b'\x06\x06', 'DEIS': b'\x06\x07',
}

TERMS = [
    ('التنانين الضوئية', 'تنانين النور'),
    ('التنين الضوئي', 'تنين النور'),
    ('التنانين المظلمة', 'تنانين الظلام'),
    ('التنين المظلم', 'تنين الظلام'),
    ('عائلة التنين المظلم', 'عشيرة تنين الظلام'),
    ('عائلة التنين النوراني', 'عشيرة تنين النور'),
    ('عائلة التنين', 'عشيرة التنانين'),
    ('العمدة:', 'الزعيم:'),
    ('العمدة', 'الزعيم'),
    ('للفعل! قاتل!', 'يجب أن نقاتل!'),
    ('جعلته حجرا حتى لا يؤثر عليه النار', 'حولته لحجر كي لا تؤذيه النار'),
    ('حجرا أم لا، سيجدوننا بعد ذلك!', 'سواء تحول لحجر أم لا، فسيجدوننا!'),
    ('تذكر مهمتنا كأعضاء في التنانين الضوئية', 'تذكر واجبنا كأبناء لتنانين النور'),
    ('استيقظنا محاطين بالنيران! ماذا فعلنا لنستحق هذا؟', 'استيقظنا والنار تحاصرنا! ماذا فعلنا لنستحق هذا؟'),
    ('يا للبشرية! هذا مروع!', 'يا إلهي! هذا أمر فظيع!'),
    ('أصيبت الكارثة!', 'وقعت كارثة!'),
    ('سحرها سيبقي أماننا!', 'سحرها سيحمينا!'),
    ('سيربط النيران لفترة طويلة بما فيه الكفاية للهروب!', 'سيوقف النار حتى نتمكن من الهروب!'),
    ('سحري كان قويا ذات يوم, لكن في عمري يمكنني بالكاد إخماد هذا الحريق.', 'كان سحري قوياً في شبابي، أما في كبري فبالكاد أستطيع إخماد هذه النار.'),
    ('نحن لا نعرف ما تسبب في الحريق. لحسن الحظ, الناس هنا آمنون!', 'لا نعرف سبب هذا الحريق، لكن لحسن الحظ الجميع هنا بخير!'),
    ('النار شديدة للغاية! لا يبدو الأمر طبيعيا!', 'النار قوية جداً! هذا الحريق غير طبيعي أبداً!'),
    ('هذا المبنى آمن من النيران. لكن، إلى متى، لا أعرف!', 'هذا المبنى آمن من النار، لكن لا أعرف إلى متى!'),
    ('تم احتلالها من قبل تنانين الظلام', 'احتلتها تنانين الظلام'),
    ('تم احتلالها من قبل التنانين المظلمة', 'احتلتها تنانين الظلام'),
    ('لقد استعادت HP الخاصة بك بالكامل!', 'استعدت كامل عافيتك ونقاط حياتك!'),
    ('هذا العنصر يستعيد بعض HP!', 'هذه الأداة تستعيد بعضاً من نقاط الحياة!'),
    ('هذا العنصر يستعيد HP بالكامل!', 'هذه الأداة تستعيد كامل نقاط الحياة!'),
    ('AP الخاص بك ليس مرتفعا بما يكفي!', 'نقاط طاقتك السحرية لا تكفي!'),
    ('مع علاج الفأر!', 'ومعه علاج الفأر!'),
    ('بشر عديمي الهلام!', 'أيها البشر الضعفاء!'),
    ('سأقللك!', 'تعال سأوصلك معي!'),
    ('لا تبحث أكثر!', 'فأنت في المكان المناسب!'),
    ('العلاج لا يبدو أنه يعمل!', 'يبدو أن العلاج لا ينفع!'),
    ('العلاج أعادني للحياة!', 'لقد أعادني العلاج للحياة!'),
    ('تأخذ مخاطرة كبيرة، لكنني أفهم لماذا!', 'الأميرة تخاطر بحياتها، لكني أفهم سبب ذلك!'),
    ('الهواء العادم يتم تصفيته والهواء النقي يدخل إلى القلعة!', 'خرج الهواء الفاسد ودخل هواء نقي إلى القلعة!'),
]

def parse_token(t_str):
    token = t_str[1:-1].strip()
    t_parts = token.split()
    base_t = t_parts[0]
    out = bytearray()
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
    return bytes(out)

def balance_line_colors(lines):
    out = []
    color_active = False
    for line in lines:
        if color_active:
            line = '{COLOR}' + line
        count = line.count('{COLOR}')
        if count % 2 != 0:
            color_active = not color_active
            if color_active:
                line = line + '{COLOR}'
        out.append(line)
    return out

def flow_wrap_dialogue(text, max_chars=24, max_lines_per_page=3):
    text = text.replace('\\n', ' ').replace('\n', ' ')
    text = re.sub(r'(\{0xF7\})+', '...', text)
    pages = text.split('{NEW}')
    all_pages = []
    
    for page in pages:
        words = [w.strip() for w in re.split(r'\s+', page) if w.strip()]
        wrapped_lines = []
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
            
        balanced_lines = balance_line_colors(wrapped_lines)
        
        for i in range(0, len(balanced_lines), max_lines_per_page):
            chunk = balanced_lines[i:i+max_lines_per_page]
            all_pages.append('\n'.join(chunk))
            
    return '{NEW}'.join(all_pages)

def encode_line(line):
    chunks = [c for c in re.split(r'(\{[^{}]+\})', line) if c]
    rev_chunks = chunks[::-1]
    out = bytearray()
    for c in rev_chunks:
        if c.startswith('{') and c.endswith('}'):
            out.extend(parse_token(c))
        else:
            out.extend(reversed(shape_line(c)))
    return bytes(out)

def encode_full_entry(entry_text, is_story=False):
    entry_text = entry_text.replace('\\n', ' ').replace('\n', ' ')
    entry_text = re.sub(r'(\{0xF7\})+', '...', entry_text)
    entry_text = entry_text.replace('\\"', '"').replace('\\', '')
    entry_text = entry_text.replace('\u0640', '')
    entry_text = entry_text.replace('他知道', 'يعلم').replace('不会让', 'لن تدع')
    
    for old, new in TERMS:
        entry_text = entry_text.replace(old, new)
        
    if is_story:
        entry_text = flow_wrap_dialogue(entry_text, max_chars=24, max_lines_per_page=3)

    pages = entry_text.split('{NEW}')
    out = bytearray()
    for p_idx, page in enumerate(pages):
        lines = [ln.strip() for ln in page.split('\n') if ln.strip()]
        for l_idx, line in enumerate(lines):
            out.extend(encode_line(line))
            if l_idx < len(lines) - 1:
                out.append(0x03) # line separator
        if p_idx < len(pages) - 1:
            out.append(0x09) # page separator ({NEW})
            
    return bytes(out)

doc = IncDoc(r'C:\Users\reva4\Desktop\Arabic_BOF_Project\story.inc')
entries = {e.label: ''.join(l[3] for l in e.lines) for e in doc.entries if e.label}

test_keys = [
    'gUnknown_08189672', # Screenshot 1 & 2 (Sara: No... I must do my part)
    'gUnknown_0818C9D4', # Screenshot 3 (Take her to the commander!)
    'gUnknown_0818CA1B', # Screenshot 4 (Soldier: we will search area later)
    'gUnknown_0818EB4F', # Screenshot 5 (Jade: I think not. We have the goddess keys)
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
