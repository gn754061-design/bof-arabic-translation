import os

path = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

new_render16 = '''def _render16(cp):
    """8×16: خط Noto Kufi مع ضبط دقيق لاتجاهات الوصل وسد الفراغات بالكامل."""
    size = 16
    for _ in range(7):
        f = ImageFont.truetype(TTF, size)
        im = Image.new('L', (48, 48), 0)
        d = ImageDraw.Draw(im)
        d.text((20, 30), chr(cp), font=f, fill=255, anchor='ls')
        bbox = im.getbbox()
        if not bbox:
            return None
        if bbox[2] - bbox[0] <= 8 or size <= 9:
            break
        size = max(9, int(size * 8 / (bbox[2] - bbox[0])))
    top = 30 - 13
    win = im.crop((bbox[0], top, min(bbox[2], bbox[0] + 8), top + 16))
    canvas = Image.new('L', (8, 16), 0)
    canvas.paste(win, (max(0, min(8 - win.width, (8 - win.width) // 2)), 0))
    px = canvas.load()
    rows = [list(''.join('#' if px[x, y] >= 90 else '.' for x in range(8))) for y in range(16)]

    import unicodedata
    name = unicodedata.name(chr(cp), '')
    is_init = 'INITIAL' in name
    is_medi = 'MEDIAL' in name
    is_fin  = 'FINAL' in name
    is_iso  = 'ISOLATED' in name

    # تحسين شكل الحاء / الجيم / الخاء الوسطية
    if cp in (0xFEA4, 0xFEA0, 0xFEA8):
        rows[7]  = list('..####..')
        rows[8]  = list('.#...#..')
        rows[9]  = list('....#...')
        rows[10] = list('...#....')
        rows[11] = list('..#.....')
        rows[12] = list('########')
        if cp == 0xFEA8: rows[5] = list('...#....')  # خ
        if cp == 0xFEA0: rows[14] = list('...#....') # ج
    elif cp == 0xFE8E:  # الألف المتصلة من اليمين (نهائية)
        for y in range(1, 12):
            rows[y] = list('..#.....')
        rows[12] = list('..######')

    # اتجاهات الوصل في خط الأساس (الصف 12) على شاشة GBA:
    # اليمين (x=7) يواجه الحرف السابق -> يتصل إذا كان نهائياً أو وسطياً
    connects_right = is_fin or is_medi
    # اليسار (x=0) يواجه الحرف التالي -> يتصل إذا كان أولياً أو وسطياً
    connects_left = is_init or is_medi

    if connects_left:
        if any(rows[12][x] == '#' for x in range(4)):
            rows[12][0] = '#'
            rows[12][1] = '#'
    else:
        rows[12][0] = '.'

    if connects_right:
        if any(rows[12][x] == '#' for x in range(4, 8)):
            rows[12][6] = '#'
            rows[12][7] = '#'
    else:
        rows[12][7] = '.'

    if not any('#' in ''.join(r) for r in rows):
        return None
    return [''.join(r) for r in rows]'''

start = text.find('def _render16(cp):')
end = text.find('def _render8(cp):')
assert start != -1 and end != -1, "render16 or render8 not found"
text = text[:start] + new_render16 + '\n\n' + text[end:]

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated ar_glyphs_v6.py with perfect connection logic!')
