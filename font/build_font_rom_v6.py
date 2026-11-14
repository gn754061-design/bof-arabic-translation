#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_font_rom_v6.py — يبني روم الاختبار v6 من الروم الأوروبي النظيف.
البنية المؤكدة empirically:
  LARGE 0x2F76A0: رمز c -> النصف العلوي بلاطة (2c+1)، السفلي بلاطة (2c)   [448 بلاطة]
  BOLD  0x3016A0: نفس البنية
  SMALL 0x2F5AA0: رمز c -> بلاطة 8×8 واحدة                                [224 بلاطة]
النصوص الاختبارية بنفس عناوين v5:
  0x188F4C أول حوار قصة | 0x211A36 حوار المقدمة | 0x1831A9/CD/FC تحذيرات الحفظ
"""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, '.')
from ar_glyphs_v6 import ART16, ART8, CP2CODE, shape_line
from PIL import Image, ImageDraw

SRC = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
OUTDIR = '.'
OUT = f'{OUTDIR}/BOF_ARABIC_V6_TEST.gba'
LARGE = 0x2F76A0
BOLD = 0x3016A0
SMALL = 0x2F5AA0

STORY_DIALOG = 0x188F4C
ATTRACT = 0x211A36
WARNINGS = [(0x1831A9, 'السلام عليكم'), (0x1831CD, 'كيف الحال؟'), (0x1831FC, 'الله أكبر')]

def tile_bytes_rows(rows):
    """8 صفوف نصية -> 32 بايت 4bpp (حبر = لون 1)."""
    out = bytearray(32)
    for y in range(8):
        row = rows[y]
        for xb in range(4):
            lo = 1 if row[xb*2] == '#' else 0
            hi = 1 if row[xb*2+1] == '#' else 0
            out[y*4 + xb] = (hi << 4) | lo
    return bytes(out)

def main():
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(f'{OUTDIR}/proof', exist_ok=True)
    rom = bytearray(open(SRC, 'rb').read())
    orig = bytes(rom)

    # ---- 1) الخطوط
    # البنية الحقيقية للمحرك (waku.s sub_80A48DC و battle.s sub_80C3D44):
    # الخط الكبير والعريض 8x16 مقسم إلى شرائط أفقية من 32 حرفاً:
    # arg = code - 0x20
    # tile_top = ((arg & 0xe0) * 2) + (arg & 0x1f)
    # tile_bot = tile_top + 32  (أو tile_top*32 + 0x400)
    # الخط الصغير 8x8: عند (code - 0x20)*32
    n = 0
    for code in sorted(ART16):
        art = ART16[code]
        top = art[0:8]
        bot = art[8:16]
        tb_top = tile_bytes_rows(top)
        tb_bot = tile_bytes_rows(bot)

        arg = code - 0x20
        tile_top = ((arg & 0xe0) * 2) + (arg & 0x1f)
        tile_bot = tile_top + 32

        for base in (LARGE, BOLD):
            off_top = base + tile_top * 32
            off_bot = base + tile_bot * 32
            rom[off_top:off_top+32] = tb_top
            rom[off_bot:off_bot+32] = tb_bot

        rom[SMALL + arg*32: SMALL + arg*32 + 32] = tile_bytes_rows(ART8[code])
        n += 1
    print(f'wrote {n} Arabic glyphs: LARGE@{hex(LARGE)} BOLD@{hex(BOLD)} SMALL@{hex(SMALL)}')

    # ---- 2) النصوص الاختبارية
    def put(addr, text):
        e = orig.index(b'\x00', addr)
        new = b''
        lines = text.split('\n')
        for i, ln in enumerate(lines):
            new += bytes(reversed(shape_line(ln)))   # RTL العربي القياسي الصحيح
            if i < len(lines) - 1:
                new += b'\x03'
        new += b'\x00'
        assert len(new) <= e - addr + 1, (hex(addr), len(new), e - addr)
        rom[addr:addr+len(new)] = new
        for i in range(addr + len(new), e):
            rom[i] = 0x00
        print(f'text @{hex(addr)}: {text!r} ({len(new)}B, was {e-addr}B)')

    put(0x183140, 'اللغة')  # LANGUAGE
    put(0x183158, 'عربي')   # English
    put(STORY_DIALOG, 'افيق ايها المحارب!')
    put(ATTRACT, 'السلام عليكم\nكيف الحال؟\nالله أكبر')
    for addr, t in WARNINGS:
        put(addr, t)

    open(OUT, 'wb').write(rom)
    diff = sum(1 for a, b in zip(orig, rom) if a != b)
    print('total changed bytes:', diff)
    print('saved', OUT)

    # ---- 3) إثبات: رندرة من الروم المكتوب نفسه (كما يركبها المحرك: علوي=2c+1 سفلي=2c، معكوس RTL)
    rom2 = open(OUT, 'rb').read()
    SC = 4
    def rom_tile(base, idx):
        rows = []
        for y in range(8):
            row = ''
            for xb in range(4):
                b = rom2[base + idx*32 + y*4 + xb]
                row += ('#' if (b & 0xF) else '.') + ('#' if (b >> 4) else '.')
            rows.append(row)
        return rows

    def render_codes(codes):
        n_ = len(codes)
        im = Image.new('RGB', ((n_+2)*8*SC, 16*SC), (24, 28, 150))
        for i, c in enumerate(codes):
            x = (n_-1-i)*8*SC
            arg = c - 0x20
            ttop_idx = ((arg & 0xe0) * 2) + (arg & 0x1f)
            tbot_idx = ttop_idx + 32
            ttop = rom_tile(LARGE, ttop_idx)
            tbot = rom_tile(LARGE, tbot_idx)
            for y in range(16):
                row = ttop[y] if y < 8 else tbot[y-8]
                for xx, ch in enumerate(row):
                    if ch == '#':
                        for sy in range(SC):
                            for sx in range(SC):
                                im.putpixel((x+xx*SC+sx, y*SC+sy), (255, 255, 255))
        return im

    tests = [('السلام عليكم', 'salam'), ('كيف الحال؟', 'kaif'), ('الله', 'allah'),
             ('افيق ايها المحارب!', 'warrior'), ('الله أكبر', 'akbar'),
             ('مملكة ظلام لا قرآن صبر عليك', 'story')]
    imgs = [render_codes(shape_line(t)) for t, _ in tests]
    W = max(i.width for i in imgs) + 8
    H = sum(i.height + 10 for i in imgs) + 10
    sheet = Image.new('RGB', (W, H), (10, 10, 10))
    y = 6
    for im in imgs:
        sheet.paste(im, (4, y)); y += im.height + 10
    sheet.save(f'{OUTDIR}/proof/v6_from_rom_golden.png')
    print('saved', f'{OUTDIR}/proof/v6_from_rom_golden.png')

    # ورقة كل الأشكال من الروم
    cols = 16
    rows_n = (len(ART16) + cols - 1) // cols
    S = 2
    sheet2 = Image.new('RGB', (cols*(8*S+4), rows_n*(16*S+14)), (24, 28, 150))
    d2 = ImageDraw.Draw(sheet2)
    for i, code in enumerate(sorted(ART16)):
        gx, gy = i % cols, i // cols
        x0, y0 = gx*(8*S+4), gy*(16*S+14)+12
        arg = code - 0x20
        ttop_idx = ((arg & 0xe0) * 2) + (arg & 0x1f)
        tbot_idx = ttop_idx + 32
        ttop = rom_tile(LARGE, ttop_idx)
        tbot = rom_tile(LARGE, tbot_idx)
        for yy in range(16):
            row = ttop[yy] if yy < 8 else tbot[yy-8]
            for xx, ch in enumerate(row):
                if ch == '#':
                    for sy in range(S):
                        for sx in range(S):
                            sheet2.putpixel((x0+xx*S+sx, y0+yy*S+sy), (255, 255, 255))
        d2.text((x0, y0-11), f'{code:02X}', fill=(255, 255, 0))
    sheet2.save(f'{OUTDIR}/proof/v6_glyph_sheet_from_rom.png')
    print('saved', f'{OUTDIR}/proof/v6_glyph_sheet_from_rom.png')

if __name__ == '__main__':
    main()
