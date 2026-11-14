import os

path = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update font
text = text.replace("TTF = 'Arabixel-Basic.ttf'", "TTF = 'RooyinFree-RegularDots2.ttf'")
text = text.replace("TTF = 'NotoKufiArabic-Regular.ttf'", "TTF = 'RooyinFree-RegularDots2.ttf'")

# 2. Update _render16
old_render16 = '''def _render16(cp):
    """8×16: الأساس عند الصف 13، تصغير تلقائي للعرض > 8."""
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
    rows = [''.join('#' if px[x, y] >= 100 else '.' for x in range(8)) for y in range(16)]
    if not any('#' in r for r in rows):
        return None
    return rows'''

new_render16 = '''def _render16(cp):
    """8×16 لخط Rooyin (جولدن صن): خط بكسل يدوي مع ربط الوصلات بسلاسة."""
    f = ImageFont.truetype(TTF, 16)
    im = Image.new('L', (48, 48), 0)
    d = ImageDraw.Draw(im)
    d.text((20, 30), chr(cp), font=f, fill=255, anchor='ls')
    bbox = im.getbbox()
    if not bbox:
        return None
    top = 18
    # المحاذاة لليسار للوصل
    win = im.crop((bbox[0], top, min(bbox[2], bbox[0] + 8), top + 16))
    canvas = Image.new('L', (8, 16), 0)
    canvas.paste(win, (0, 0))
    px = canvas.load()
    rows = [list(''.join('#' if px[x, y] >= 80 else '.' for x in range(8))) for y in range(16)]

    # تمديد وصلة خط الأساس (الصفوف 10 و 11) إلى الحافة اليمنى لضمان الاتصال التام بين البلاطات
    for y in (10, 11):
        if rows[y][6] == '#' and rows[y][5] == '#':
            rows[y][7] = '#'

    return [''.join(r) for r in rows]'''

assert old_render16 in text, "old_render16 not found"
text = text.replace(old_render16, new_render16)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated ar_glyphs_v6.py with Rooyin font and smooth connections!')
