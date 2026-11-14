import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from bof_lib import IncDoc

doc_ar = IncDoc('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc')
doc_en = IncDoc('C:/Users/reva4/Desktop/bof_repo/text/english/story.inc')

print(f'Arabic entries: {len(doc_ar.entries)}, English entries: {len(doc_en.entries)}')

# Build map of english entries
en_map = {e.label: ''.join(l[3] for l in e.lines) for e in doc_en.entries if e.label}

# Terminology replacements to make text literary & accurate
TERMS = [
    ('التنانين الضوئية', 'تنانين النور'),
    ('التنين الضوئي', 'تنين النور'),
    ('التنانين المظلمة', 'تنانين الظلام'),
    ('التنين المظلم', 'تنين الظلام'),
    ('عائلة التنين المظلم', 'عشيرة تنين الظلام'),
    ('عائلة التنين النوراني', 'عشيرة تنين النور'),
    ('العمدة:', 'الزعيم:'),
    ('العمدة', 'الزعيم'),
    ('للفعل! قاتل!', 'فما لنا إلا القتال!'),
    ('جعلته حجرا حتى لا يؤثر عليه النار', 'حولته لحجر كي لا تؤذيه النيران'),
    ('حجرا أم لا، سيجدوننا بعد ذلك!', 'حجراً كان أم لا، فسيعثرون علينا!'),
    ('تذكر مهمتنا كأعضاء في التنانين الضوئية', 'تذكر رسالتنا كأبناء لتنانين النور'),
    ('استيقظنا محاطين بالنيران! ماذا فعلنا لنستحق هذا؟', 'استيقظنا والنيران تحاصرنا!\nماذا اقترفنا لنستحق هذا؟'),
]

def wrap_arabic_page(page_text, max_chars=22):
    """Wrap a single page text into lines of at most max_chars, at word boundaries."""
    # preserve existing explicit \n if already well-wrapped
    existing_lines = page_text.split(r'\n')
    new_lines = []
    for el in existing_lines:
        el = el.strip()
        if not el: continue
        # if line fits, keep it
        clean_len = len(re.sub(r'\{[^{}]+\}', '', el))
        if clean_len <= max_chars:
            new_lines.append(el)
            continue
        # needs word wrapping
        words = el.split(' ')
        cur_line = []
        cur_len = 0
        for w in words:
            w_clean = re.sub(r'\{[^{}]+\}', '', w)
            space_len = 1 if cur_line else 0
            if cur_len + space_len + len(w_clean) <= max_chars:
                cur_line.append(w)
                cur_len += space_len + len(w_clean)
            else:
                if cur_line:
                    new_lines.append(' '.join(cur_line))
                cur_line = [w]
                cur_len = len(w_clean)
        if cur_line:
            new_lines.append(' '.join(cur_line))
            
    # GBA dialogue box fits at most 3 lines per page!
    # If more than 3 lines, split into multiple pages with {NEW}
    pages = []
    for i in range(0, len(new_lines), 3):
        chunk = new_lines[i:i+3]
        pages.append(r'\n'.join(chunk))
    return '{NEW}'.join(pages)

# Test on the problem entries shown in user screenshots
test_labels = ['gUnknown_0818923A', 'gUnknown_08189343', 'gUnknown_081894A1', 'gUnknown_0818C423', 'gUnknown_0818C4BB']

for lbl in test_labels:
    entry = next((e for e in doc_ar.entries if e.label == lbl), None)
    if not entry: continue
    raw = ''.join(l[3] for l in entry.lines)
    for old, new in TERMS:
        raw = raw.replace(old, new)
    
    # Process pages
    pages = raw.split('{NEW}')
    wrapped_pages = [wrap_arabic_page(p) for p in pages]
    result = '{NEW}'.join(wrapped_pages)
    
    print('===', lbl, '===')
    print('ORIGINAL:', raw)
    print('FORMATTED:', result)
    print()
