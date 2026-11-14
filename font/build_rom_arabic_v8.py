#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_rom_arabic_v8.py — سكربت بناء الإصدار النهائي الكامل V8 للعبة Breath of Fire
الميزات والتصحيحات الشاملة:
  1) حل مشكلة نصوص القصة والمشاهد المعروضة على الشاشة (fullscreen cutscenes):
     - الحفاظ التام على فواصل الأسطر (0x03) والأسطر الفارغة الفاصلة بين الفقرات،
       مما يمنع تداخل الأسطر أو تشوهها على الشاشة.
  2) ترجمة نصوص وقوائم المعارك والقوائم الداخلية بالكامل:
     - أوامر المعركة: هجوم (ATTK)، سحر (SPEL)، أداة (ITEM)، تبدل (CHNG)، دفاع (DFND)، أخطأ (Miss)، رد (Cntr)، ضربة (Slam).
     - قائمة الأدوات والإيقاف: أداة، سحر، عتاد، بدل، تغيير، تم، أمر، رمي، رتب.
     - خصائص الشخصيات: هجوم، دفاع، نشاط، ذكاء، مصير، دفاع.س، سيف، ترس، بدن، تاج، آخر، قوة، حيوية، سرعة، حكمة، حظ.
     - شاشة البداية والخيارات: متابعة، بدء اللعب، جديد، نسخ، مسح، سرعة النص، ركض، صوت، سريع، عادي، بطيء، آلي، نعم، لا.
     - شاشة مكافأة المعركة: «حصلتم على {X} خبرة \n و {Y} ذهب.» في سطرين محكمين لمنع أي خروج عن الصندوق.
  3) حل مشكلة الفراغات والنصوص المفقودة:
     - إزالة وسم {END} قبل تقسيم الأسطر وعكسها لمنع انقلابه إلى أول بايت (0x00).
  4) حل مشكلة خروج النص عن الإطار:
     - ضبط فواصل الأسطر بحد أقصى 20 حرفاً للسطر و3 أسطر بالصندوق كحد أقصى.
  5) حل مشكلة علامات الاستفهام المقلوبة:
     - حقن رسم علامة الاستفهام العربية الأصلية (؟) في البلاطة 0x46.
  6) حل مشكلة ظهور "لألألأ":
     - استبدال وسم الوقف {0xF7} بنقاط التوقف الأصيلة (...).
  7) تبسيط المفردات لغوياً وفق السياق الأصلي للعبة.
"""
import os, sys, struct, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ar_glyphs_v6 import ART16, ART8, CP2CODE, shape_line, _render16, _render8
from bof_lib import IncDoc

SRC_ROM = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
OUT_ROM = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\BOF_ARABIC_V8.gba'
DESKTOP_ROM = r'C:\Users\reva4\Desktop\BOF_ARABIC_V8.gba'

LARGE = 0x2F76A0
BOLD  = 0x3016A0
SMALL = 0x2F5AA0

TOKEN_MAP = {
    'END': b'\x00', 'NEW': b'\x09', 'COLOR': b'\x04', 'PLAYER': b'\x05',
    'NAME': b'\x06', 'CODE7': b'\x07', 'CODE8': b'\x08', 'STRING': b'\x0A',
    'ITEM': b'\x0B', 'WEAPON': b'\x0C', 'DEFENSE': b'\x0D', 'KANJI': b'\x01',
    'RYU': b'\x06\x00', 'GILLIAM': b'\x06\x01', 'NINA': b'\x06\x02',
    'BUILDER': b'\x06\x03', 'MANILLO': b'\x06\x04', 'DANC': b'\x06\x05',
    'MOG': b'\x06\x06', 'DEIS': b'\x06\x07',
}

TERMS = [
    # المصطلحات الأساسية
    ('التنانين الضوئية', 'تنانين النور'),
    ('التنين الضوئي', 'تنين النور'),
    ('التنانين المظلمة', 'تنانين الظلام'),
    ('التنين المظلم', 'تنين الظلام'),
    ('عائلة التنين المظلم', 'عشيرة تنين الظلام'),
    ('عائلة التنين النوراني', 'عشيرة تنين النور'),
    ('عائلة التنين', 'عشيرة التنانين'),
    ('العمدة:', 'الزعيم:'),
    ('العمدة', 'الزعيم'),
    ('عمدة', 'زعيم'),

    # تبسيط المفردات وتصحيح العبارات الغريبة
    ('سعير', 'نار'),
    ('السعير', 'النار'),
    ('للفعل! قاتل!', 'يجب أن نقاتل!'),
    ('بشر عديمي الهلام!', 'أيها البشر الضعفاء!'),
    ('يا هلام!', 'يا وغد!'),
    ('خذ هذا، يا هلام!', 'خذ هذه الضربة، أيها الوغد!'),
    ('لم حتى تجمد!', 'لم يتجمد حتى!'),
    ('سأقللك!', 'سآخذك معي!'),
    ('سيربط النيران', 'سيوقف النيران'),
    ('أشرتم النار', 'أشعلتم النار'),
    ('أصيبت الكارثة!', 'وقعت كارثة!'),
    ('سحرها سيبقي أماننا!', 'سحرها سيحمينا!'),
    ('سيربط النيران لفترة طويلة بما فيه الكفاية للهروب!', 'سيوقف النار حتى نتمكن من الهروب!'),
    ('سحري كان قويا ذات يوم, لكن في عمري يمكنني بالكاد إخماد هذا الحريق.', 'كان سحري قوياً في شبابي، أما في كبري فبالكاد أستطيع إخماد هذه النار.'),
    ('نحن لا نعرف ما تسبب في الحريق. لحسن الحظ, الناس هنا آمنون!', 'لا نعرف سبب هذا الحريق، لكن لحسن الحظ الجميع هنا بخير!'),
    ('النار شديدة للغاية! لا يبدو الأمر طبيعيا!', 'النار قوية جداً! هذا الحريق غير طبيعي أبداً!'),
    ('هذا المبنى آمن من النيران. لكن، إلى متى، لا أعرف!', 'هذا المبنى آمن من النار، لكن لا أعرف إلى متى!'),
    ('جعلته حجرا حتى لا يؤثر عليه النار', 'حولته لحجر كي لا تؤذيه النار'),
    ('حجرا أم لا، سيجدوننا بعد ذلك!', 'سواء تحول لحجر أم لا، فسيجدوننا!'),
    ('تذكر مهمتنا كأعضاء في التنانين الضوئية', 'تذكر واجبنا كأبناء لتنانين النور'),
    ('استيقظنا محاطين بالنيران! ماذا فعلنا لنستحق هذا؟', 'استيقظنا والنار تحاصرنا! ماذا فعلنا لنستحق هذا؟'),
    ('يا للبشرية! هذا مروع!', 'يا إلهي! هذا أمر فظيع!'),
    ('تم احتلالها من قبل تنانين الظلام', 'احتلتها تنانين الظلام'),
    ('تم احتلالها من قبل التنانين المظلمة', 'احتلتها تنانين الظلام'),
    ('لقد استعادت HP الخاصة بك بالكامل!', 'استعدت كامل نقاط الحياة!'),
    ('هذا العنصر يستعيد بعض HP!', 'هذه الأداة تستعيد بعضاً من نقاط الحياة!'),
    ('هذا العنصر يستعيد HP بالكامل!', 'هذه الأداة تستعيد كامل نقاط الحياة!'),
    ('AP الخاص بك ليس مرتفعا بما يكفي!', 'نقاط طاقتك السحرية لا تكفي!'),
    ('مع علاج الفأر!', 'ومعه علاج الفأر!'),
    ('لا تبحث أكثر!', 'فأنت في المكان المناسب!'),
    ('العلاج لا يبدو أنه يعمل!', 'يبدو أن الدواء لا ينفع!'),
    ('العلاج أعادني للحياة!', 'لقد رد الدواء إلي عافيتي!'),
    ('تأخذ مخاطرة كبيرة، لكنني أفهم لماذا!', 'تخاطر بنفسها، لكني أفهم سبب ذلك!'),
    ('الهواء العادم يتم تصفيته والهواء النقي يدخل إلى القلعة!', 'خرج الهواء الفاسد ودخل هواء نقي إلى القلعة!'),
    ('سارا: لا تخدعي، {RYU}!', 'سارا: لا تنخدع يا {RYU}!'),
    ('لا تخدعي!', 'لا تنخدع!'),
    ('العالم مدين لك. اذهب! محاربين، اذهب!', 'العالم مدين لك. انطلقوا أيها المحاربون!'),
    ('لقد قلبت الطاولة على إلهة الدمار!', 'لقد هزمت إلهة الدمار!'),
    ('ليس لدي ندم في تركك.', 'سأرحل وأنا مطمئنة عليك.'),
    ('المرأة العجوز: استيقظي يا الأميرة! نكبر جميعا! لا يمكنك إيقافه!', 'أيتها العجوز: استيقظي يا أميرة! كلنا نكبر في السن!'),
]

# القوائم الثابتة: معارك، أدوات، شاشة الحالة، البداية
MENU_TRANSLATIONS = [
    # 1) أوامر المعركة
    ('ATTK', 0x216678, 5, 'هجوم'),
    ('SPEL', 0x21667D, 5, 'سحر'),
    ('ITEM', 0x216682, 5, 'أداة'),
    ('CHNG', 0x216687, 5, 'تبدل'),
    ('DFND', 0x2166D1, 5, 'دفاع'),
    ('Miss', 0x216711, 5, 'أخطأ'),
    ('Cntr', 0x216716, 5, 'رد'),
    ('Slam', 0x21671B, 5, 'ضربة'),

    # 2) قائمة الأدوات والإيقاف
    ('USE',  0x20B48A, 4, 'أمر'),
    ('DSCD', 0x20B48E, 5, 'رمي'),
    ('CHNG', 0x20B493, 5, 'بدل'),
    ('SORT', 0x20B498, 5, 'رتب'),
    ('ITEM', 0x20B4E7, 5, 'أداة'),
    ('SPEL', 0x20B4EC, 5, 'سحر'),
    ('EQIP', 0x20B4F1, 5, 'عتاد'),
    ('SWCH', 0x20B4F6, 5, 'بدل'),
    ('CHNG', 0x20B4FB, 5, 'غير'),
    ('END',  0x20B500, 4, 'تم'),

    # 3) شاشة الحالة والعتاد
    ('ATTACK',  0x215C9A, 7, 'هجوم'),
    ('DEFENSE', 0x215CA1, 8, 'دفاع'),
    ('ACTIVE',  0x215CA9, 7, 'نشاط'),
    ('INTLGCE', 0x215CB0, 8, 'ذكاء'),
    ('FATE',    0x215CB8, 5, 'مصير'),
    ('MAG DEF', 0x215CBD, 8, 'دفاع.س'),
    ('WPN',     0x215CCD, 4, 'سيف'),
    ('SHD',     0x215CD1, 4, 'ترس'),
    ('ARM',     0x215CD5, 4, 'بدن'),
    ('HLM',     0x215CD9, 4, 'تاج'),
    ('ETC',     0x215CDD, 4, 'آخر'),
    ('STRNGTH', 0x215CE8, 8, 'قوة'),
    ('VIGOR',   0x215CF0, 6, 'حيوية'),
    ('AGILITY', 0x215CF6, 8, 'سرعة'),
    ('WISDOM',  0x215CFE, 7, 'حكمة'),
    ('LUCK',    0x215D05, 5, 'حظ'),

    # 4) شاشة البداية والحفظ
    ('SCENARIO',   0x183272, 9, 'متابعة'),
    ('GAME START', 0x18327B, 11, 'بدء اللعب'),
    ('NEW GAME',   0x183286, 9, 'جديد'),
    ('COPY',       0x18328F, 5, 'نسخ'),
    ('ERASE',      0x183294, 6, 'مسح'),
    ('Text Speed', 0x1832A4, 11, 'سرعة النص'),
    ('Dash',       0x1832AF, 5, 'ركض'),
    ('Music',      0x1832B9, 6, 'صوت'),
    ('Fast',       0x1832C3, 5, 'سريع'),
    ('Nrml',       0x1832C8, 5, 'عادي'),
    ('Slow',       0x1832CD, 5, 'بطيء'),
    ('Auto',       0x1832D7, 5, 'آلي'),
    ('ON',         0x1832E6, 3, 'صح'),
    ('OFF',        0x1832E9, 4, 'خطأ'),
]

def tile_bytes_rows(rows):
    out = bytearray(32)
    for y in range(8):
        row = rows[y]
        for xb in range(4):
            lo = 1 if row[xb*2] == '#' else 0
            hi = 1 if row[xb*2+1] == '#' else 0
            out[y*4 + xb] = (hi << 4) | lo
    return bytes(out)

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

def flow_wrap_dialogue(text, max_chars=20, max_lines_per_page=3):
    text = text.replace('\\n', ' ').replace('\n', ' ')
    text = re.sub(r'(\{0xF7\})+', '...', text)
    pages = text.split('{NEW}')
    all_pages = []

    for page in pages:
        items = re.findall(r'\{[^{}]+\}|\S+', page)
        wrapped_lines = []
        cur = []
        cur_len = 0

        for item in items:
            if item.startswith('{') and item.endswith('}'):
                if 'COLOR' in item:
                    item_len = 0
                else:
                    item_len = 5 # تقدير سعة المتغير الرقمي أو النصي
            else:
                item_len = len(item)

            space = 1 if cur else 0
            if cur_len + space + item_len <= max_chars:
                cur.append(item)
                cur_len += space + item_len
            else:
                if cur:
                    wrapped_lines.append(' '.join(cur))
                cur = [item]
                cur_len = item_len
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

def encode_full_entry(entry_text, is_story=False, is_cutscene=False):
    has_end = '{END}' in entry_text
    entry_text = entry_text.replace('{END}', '')
    entry_text = entry_text.replace('\\n', '\n') # استبدال \n بفاصل أسطر حقيقي أولاً قبل أي معالجة للرموز
    entry_text = re.sub(r'(\{0xF7\})+', '...', entry_text)
    entry_text = entry_text.replace('\\"', '"').replace('\\', '')
    entry_text = entry_text.replace('\u0640', '')
    entry_text = entry_text.replace('他知道', 'يعلم').replace('不会让', 'لن تدع')

    for old, new in TERMS:
        entry_text = entry_text.replace(old, new)

    if is_cutscene:
        # المشاهد التمهيدية: الحفاظ الصارم على فواصل الأسطر لضمان ظهور النص واضحاً ومنسقاً
        lines = entry_text.split('\n')
        out = bytearray()
        for l_idx, line in enumerate(lines):
            line = line.strip()
            if line:
                out.extend(encode_line(line))
            if l_idx < len(lines) - 1:
                out.append(0x03)
        if has_end:
            out.append(0x00)
        return bytes(out)

    if is_story:
        entry_text = flow_wrap_dialogue(entry_text, max_chars=20, max_lines_per_page=3)

    pages = entry_text.split('{NEW}')
    out = bytearray()
    for p_idx, page in enumerate(pages):
        lines = [ln.strip() for ln in page.split('\n') if ln.strip()]
        for l_idx, line in enumerate(lines):
            out.extend(encode_line(line))
            if l_idx < len(lines) - 1:
                out.append(0x03)
        if p_idx < len(pages) - 1:
            out.append(0x09)

    if has_end or is_story:
        out.append(0x00)

    return bytes(out)

def inject_menus(rom, orig):
    print('Injecting translated battle, pause, stat, and title menus...')
    count = 0
    for name, addr, max_len, ar_text in MENU_TRANSLATIONS:
        enc = bytes(reversed(shape_line(ar_text))) + b'\x00'
        assert len(enc) <= max_len, f"Menu overflow for {name} ({len(enc)} > {max_len})"
        rom[addr : addr + len(enc)] = enc
        # تصفير البايتات الزائدة
        for pad_addr in range(addr + len(enc), addr + max_len):
            rom[pad_addr] = 0x00
        count += 1
    print(f'Successfully injected {count} menu labels.')

def main():
    print('=== BOF ARABIC V8 BUILDER (ENHANCED) ===')
    print('Loading clean base ROM...')
    rom = bytearray(open(SRC_ROM, 'rb').read())
    orig = bytes(rom)
    assert len(rom) == 8388608, f"Unexpected ROM size: {len(rom)}"

    # 1) حقن الخطوط العربية في VRAM
    print('Injecting Arabic 8x16 font (125 authentic glyphs)...')
    for code, art in ART16.items():
        tb_top = tile_bytes_rows(art[0:8])
        tb_bot = tile_bytes_rows(art[8:16])
        arg = code - 0x20
        tile_top = ((arg & 0xe0) * 2) + (arg & 0x1f)
        tile_bot = tile_top + 32
        for base in (LARGE, BOLD):
            rom[base + tile_top*32 : base + tile_top*32 + 32] = tb_top
            rom[base + tile_bot*32 : base + tile_bot*32 + 32] = tb_bot
        rom[SMALL + arg*32 : SMALL + arg*32 + 32] = tile_bytes_rows(ART8[code])

    # 2) تصحيح علامة الاستفهام: استبدال البلاطة 0x46 بعلامة الاستفهام العربية الأصيلة (؟)
    print('Patching question mark tile (0x46) with authentic Arabic question mark (؟)...')
    QMARK_16 = [
        '........',
        '........',
        '........',
        '.######.',
        '#......#',
        '.......#',
        '......#.',
        '....##..',
        '....#...',
        '....#...',
        '........',
        '....#...',
        '........',
        '........',
        '........',
        '........'
    ]
    QMARK_8 = [
        '.#####..',
        '#....#..',
        '.....#..',
        '...##...',
        '...#....',
        '........',
        '...#....',
        '........'
    ]
    q_top = tile_bytes_rows(QMARK_16[0:8])
    q_bot = tile_bytes_rows(QMARK_16[8:16])
    q_arg = 0x46 - 0x20
    q_tile_top = ((q_arg & 0xe0) * 2) + (q_arg & 0x1f)
    q_tile_bot = q_tile_top + 32
    for base in (LARGE, BOLD):
        rom[base + q_tile_top*32 : base + q_tile_top*32 + 32] = q_top
        rom[base + q_tile_bot*32 : base + q_tile_bot*32 + 32] = q_bot
    rom[SMALL + q_arg*32 : SMALL + q_arg*32 + 32] = tile_bytes_rows(QMARK_8)

    # 3) حقن القوائم الثابتة في الذاكرة (معارك، أدوات، شاشة الحالة، البداية)
    inject_menus(rom, orig)

    # 4) حقن جداول النصوص ومؤشراتها بدقة
    TABLES = [
        ('story.inc',                0x188F4C, 0x19FAE8, 1792, True,  False), # قصة
        ('fullscreen_cutscenes.inc', 0x211814, 0x211DD4, 21,   False, True),  # مشاهد كاملة (مع فواصل أسطر)
        ('enemy_names.inc',          0x211E4C, 0x2121B4, 129,  False, False), # أعداء
        ('spell_descriptions.inc',   0x2123B4, 0x212AA4, 89,   False, False), # وصف التعاويذ
        ('location_names.inc',       0x212C04, 0x212E4C, 65,   False, False), # أماكن
        ('item_names.inc',           0x212F4C, 0x213268, 130,  False, False), # أدوات
        ('weapon_names.inc',         0x213468, 0x213708, 97,   False, False), # أسلحة
        ('defensive_item_names.inc', 0x213888, 0x213C88, 143,  False, False), # دروع
        ('city_names.inc',           0x213EC0, 0x213F74, 32,   False, False), # مدن
        ('magic_names.inc',          0x213FE8, 0x2141A0, 81,   False, False), # سحر
    ]

    overflow_ptr = 0x424000

    for fname, text_start, table_start, max_table_ptrs, is_story, is_cutscene in TABLES:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
        if not os.path.exists(path):
            print(f'Warning: {fname} not found!')
            continue

        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            file_text = f.read()

        doc = IncDoc(path)

        label_to_addr = {}
        curr_offset = text_start
        max_in_place = table_start

        for e in doc.entries:
            if not e.label or not e.label.startswith('gUnknown_08'):
                continue
            txt = ''.join(line[3] for line in e.lines)
            enc = encode_full_entry(txt, is_story=is_story, is_cutscene=is_cutscene)

            if curr_offset + len(enc) <= max_in_place:
                target_addr = curr_offset
                curr_offset += len(enc)
            else:
                target_addr = overflow_ptr
                overflow_ptr += len(enc)
                if overflow_ptr % 2 != 0: overflow_ptr += 1

            rom[target_addr : target_addr + len(enc)] = enc
            label_to_addr[e.label] = target_addr

        # قراءة قائمة .word لربط المؤشرات
        word_labels = re.findall(r'\.word\s+(gUnknown_[0-9A-Fa-f]{8}|0)', file_text)

        for i, word in enumerate(word_labels):
            if i >= max_table_ptrs: break
            if word == '0':
                ptr_val = 0
            elif word in label_to_addr:
                ptr_val = 0x08000000 + label_to_addr[word]
            else:
                ptr_val = int(word.replace('gUnknown_', ''), 16)

            struct.pack_into('<I', rom, table_start + i*4, ptr_val)

        print(f'{fname:26s}: {len(label_to_addr):4d} strings, {len(word_labels):4d} pointers -> table @{hex(table_start)}.')

    print(f'Overflow pool used up to {hex(overflow_ptr)} (free ROM space extends to 0x800000)')

    # حفظ الروم النهائي V8
    with open(OUT_ROM, 'wb') as f:
        f.write(rom)
    with open(DESKTOP_ROM, 'wb') as f:
        f.write(rom)

    diff = sum(1 for a, b in zip(orig, rom) if a != b)
    print(f'Total modified bytes: {diff:,} bytes')
    print(f'SUCCESS! Created BOF ARABIC V8 at:\n  - {OUT_ROM}\n  - {DESKTOP_ROM}')

if __name__ == '__main__':
    main()
