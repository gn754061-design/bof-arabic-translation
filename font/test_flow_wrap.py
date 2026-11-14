import sys, re
sys.stdout.reconfigure(encoding='utf-8')

def flow_wrap_dialogue(text, max_chars=23, max_lines_per_page=3):
    text = text.replace('\\n', ' ').replace('\n', ' ')
    # Replace {0xF7} with proper ellipsis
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
            
        for i in range(0, len(wrapped_lines), max_lines_per_page):
            chunk = wrapped_lines[i:i+max_lines_per_page]
            all_pages.append('\n'.join(chunk))
            
    return '{NEW}'.join(all_pages)

tests = [
    'جندي: إنها تملك\\nقوة التنين!{NEW} خذوها إلى\\nالقائد!{END}',
    'جندي: سنفتش المنطقة\\nلاحقا. يجب أن نتعامل\\nمعها الآن.{END}',
    'هيا سارا! هيا بنا!{NEW} سارا: لا{0xF7}{0xF7}{0xF7}\\nيجب أن أفعل دوري\\nبمفردي.{END}',
    'يشم: أظن العكس.\\nلدينا {COLOR}مفاتيح\\nالإلهة{COLOR}.{END}',
]

for t in tests:
    print('=== INPUT ===')
    print(t)
    res = flow_wrap_dialogue(t, max_chars=23, max_lines_per_page=3)
    print('=== OUTPUT ===')
    for p_idx, p in enumerate(res.split('{NEW}')):
        print(f'Page {p_idx+1}:')
        for l in p.split('\n'):
            clean_l = re.sub(r'\{[^{}]+\}', '', l)
            print(f'  [len={len(clean_l)}] {l}')
