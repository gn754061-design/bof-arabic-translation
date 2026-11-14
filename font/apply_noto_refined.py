import os

path = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Switch back to NotoKufiArabic-Regular.ttf
text = text.replace("TTF = 'RooyinFree-RegularDots2.ttf'", "TTF = 'NotoKufiArabic-Regular.ttf'")
text = text.replace("TTF = 'Arabixel-Basic.ttf'", "TTF = 'NotoKufiArabic-Regular.ttf'")

# 2. Refined _render16
new_render16 = '''def _render16(cp):
    """8×16: خط Noto Kufi مع تحسين رسم الحاء والوصلات التلقائية لمنع التقطع."""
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

    # تحسين شكل الحاء والخاء والجيم الوسطية حتى لا تظهر كالدال
    if cp == 0xFEA4:    # ح وسطية
        rows[7]  = list('..####..')
        rows[8]  = list('.#...#..')
        rows[9]  = list('....#...')
        rows[10] = list('...#....')
        rows[11] = list('..#.....')
        rows[12] = list('########')
    elif cp == 0xFEA8:  # خ وسطية
        rows[5]  = list('...#....')
        rows[7]  = list('..####..')
        rows[8]  = list('.#...#..')
        rows[9]  = list('....#...')
        rows[10] = list('...#....')
        rows[11] = list('..#.....')
        rows[12] = list('########')
    elif cp == 0xFEA0:  # ج وسطية
        rows[7]  = list('..####..')
        rows[8]  = list('.#...#..')
        rows[9]  = list('....#...')
        rows[10] = list('...#....')
        rows[11] = list('..#.....')
        rows[12] = list('########')
        rows[14] = list('...#....')
    else:
        # تمديد وصلة خط الأساس (الصف 12) للأحرف المتصلة لسد الفراغات بين البلاطات
        if any(rows[12][x] == '#' for x in range(3)):
            rows[12][0] = '#'
            rows[12][1] = '#'
        if any(rows[12][x] == '#' for x in range(5, 8)):
            rows[12][6] = '#'
            rows[12][7] = '#'

    if not any('#' in ''.join(r) for r in rows):
        return None
    return [''.join(r) for r in rows]'''

# Find def _render16 and replace until def _render8
start = text.find('def _render16(cp):')
end = text.find('def _render8(cp):')
assert start != -1 and end != -1, "render16 or render8 not found"
text = text[:start] + new_render16 + '\n\n' + text[end:]

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated ar_glyphs_v6.py successfully!')
