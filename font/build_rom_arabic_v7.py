#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_rom_arabic_v7.py — سكربت البناء النهائي لروم Breath of Fire العربية (V7)
يقوم بحقن:
  1) الخط العربي النقطي الكامل المعتمد (125 شكلاً أصيلاً بكسل-بكسل بدون دمج مشوه).
  2) كافة النصوص من ملفات .inc (القصة، الأسلحة، الدروع، الأدوات، الأعداء، المدن، الأماكن، السحر، إلخ).
  3) ربط مؤشرات الجداول عبر قراءة توجيهات .word الأصلية في نهاية كل ملف (مطابقة بنسبة 100%).
  4) القوائم الأساسية وتحذيرات الحفظ.
"""
import os, sys, struct, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ar_glyphs_v6 import ART16, ART8, CP2CODE, shape_line
from bof_lib import IncDoc

SRC_ROM = r'C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba'
OUT_ROM = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\BOF_ARABIC_V7.gba'

LARGE = 0x2F76A0
BOLD  = 0x3016A0
SMALL = 0x2F5AA0

TOKEN_MAP = {
    'END': b'\x00',
    'NEW': b'\x09',
    'COLOR': b'\x04',
    'PLAYER': b'\x05',
    'NAME': b'\x06',
    'CODE7': b'\x07',
    'CODE8': b'\x08',
    'STRING': b'\x0A',
    'ITEM': b'\x0B',
    'WEAPON': b'\x0C',
    'DEFENSE': b'\x0D',
    'KANJI': b'\x01',
    'RYU': b'\x06\x00',
    'GILLIAM': b'\x06\x01',
    'NINA': b'\x06\x02',
    'BUILDER': b'\x06\x03',
    'MANILLO': b'\x06\x04',
    'DANC': b'\x06\x05',
    'MOG': b'\x06\x06',
    'DEIS': b'\x06\x07',
}

def tile_bytes_rows(rows):
    out = bytearray(32)
    for y in range(8):
        row = rows[y]
        for xb in range(4):
            lo = 1 if row[xb*2] == '#' else 0
            hi = 1 if row[xb*2+1] == '#' else 0
            out[y*4 + xb] = (hi << 4) | lo
    return bytes(out)

def encode_text_run(run):
    if not run: return b''
    lines = run.split('\n')
    encoded_lines = []
    for ln in lines:
        if ln:
            encoded_lines.append(bytes(reversed(shape_line(ln))))
        else:
            encoded_lines.append(b'')
    return b'\x03'.join(encoded_lines)

def encode_full_entry(entry_text):
    entry_text = entry_text.replace('\u0640', '') # إزالة التطويل
    entry_text = entry_text.replace('他知道', 'يعلم')
    entry_text = entry_text.replace('不会让', 'لن تدع')
    entry_text = entry_text.replace('\\"', '"').replace('\\n', '\n').replace('\\', '')
    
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
            out.extend(encode_text_run(p))
    return bytes(out)

def main():
    print('Loading clean base ROM (Europe En,Fr,De)...')
    rom = bytearray(open(SRC_ROM, 'rb').read())
    orig = bytes(rom)
    assert len(rom) == 8388608, f"Unexpected ROM size: {len(rom)}"

    # 1) حقن الخطوط في VRAM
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

    # 2) حقن القوائم الثابتة
    def put_fixed(addr, text):
        e = orig.index(b'\x00', addr)
        new = b''
        lines = text.split('\n')
        for i, ln in enumerate(lines):
            new += bytes(reversed(shape_line(ln)))
            if i < len(lines) - 1: new += b'\x03'
        new += b'\x00'
        assert len(new) <= e - addr + 1, f"Fixed text overflow @{hex(addr)}"
        rom[addr:addr+len(new)] = new
        for i in range(addr + len(new), e): rom[i] = 0x00

    print('Injecting menus and system text...')
    put_fixed(0x183140, 'اللغة')
    put_fixed(0x183158, 'عربي')
    put_fixed(0x1831A9, 'السلام عليكم')
    put_fixed(0x1831CD, 'كيف الحال؟')
    put_fixed(0x1831FC, 'الله أكبر')
    put_fixed(0x211A36, 'السلام عليكم\nكيف الحال؟\nالله أكبر')

    # 3) حقن جداول النصوص ومؤشراتها
    TABLES = [
        ('story.inc',                0x188F4C, 0x19FAE8, 1792), # قصة
        ('fullscreen_cutscenes.inc', 0x211814, 0x211DD4, 21),   # مشاهد
        ('enemy_names.inc',          0x211E4C, 0x2121B4, 129),  # أعداء
        ('spell_descriptions.inc',   0x2123B4, 0x212AA4, 89),   # وصف التعاويذ
        ('location_names.inc',       0x212C04, 0x212E4C, 65),   # أماكن
        ('item_names.inc',           0x212F4C, 0x213268, 130),  # أدوات
        ('weapon_names.inc',         0x213468, 0x213708, 97),   # أسلحة
        ('defensive_item_names.inc', 0x213888, 0x213C88, 143),  # دروع
        ('city_names.inc',           0x213EC0, 0x213F74, 32),   # مدن
        ('magic_names.inc',          0x213FE8, 0x2141A0, 81),   # سحر
    ]

    overflow_ptr = 0x424000 # منطقة فارغة آمنة تماماً في الروم (4 ميجابايت فارغة)

    for fname, text_start, table_start, max_table_ptrs in TABLES:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
        if not os.path.exists(path):
            print(f'Warning: {fname} not found!')
            continue
        
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            file_text = f.read()

        doc = IncDoc(path)
        
        # 1. تشفير وحقن كل المدخلات النصية
        label_to_addr = {}
        curr_offset = text_start
        max_in_place = table_start
        
        for e in doc.entries:
            if not e.label or not e.label.startswith('gUnknown_08'):
                continue
            txt = ''.join(line[3] for line in e.lines)
            enc = encode_full_entry(txt)
            if not enc.endswith(b'\x00'):
                enc += b'\x00'
            
            if curr_offset + len(enc) <= max_in_place:
                target_addr = curr_offset
                curr_offset += len(enc)
            else:
                target_addr = overflow_ptr
                overflow_ptr += len(enc)
                if overflow_ptr % 2 != 0: overflow_ptr += 1
            
            rom[target_addr : target_addr + len(enc)] = enc
            label_to_addr[e.label] = target_addr

        # 2. قراءة قائمة .word الدقيقة لربط المؤشرات بنفس الترتيب البرمجي 100%
        word_labels = re.findall(r'\.word\s+(gUnknown_[0-9A-Fa-f]{8}|0)', file_text)
        
        # كتابة المؤشرات في جدول الروم
        for i, word in enumerate(word_labels):
            if i >= max_table_ptrs:
                break
            if word == '0':
                ptr_val = 0
            elif word in label_to_addr:
                ptr_val = 0x08000000 + label_to_addr[word]
            else:
                ptr_val = int(word.replace('gUnknown_', ''), 16)
            
            struct.pack_into('<I', rom, table_start + i*4, ptr_val)

        print(f'{fname:26s}: {len(label_to_addr):4d} strings, {len(word_labels):4d} pointers -> table @{hex(table_start)}.')

    print(f'Overflow pool used up to {hex(overflow_ptr)} (free ROM space extends to 0x800000)')

    # حفظ الروم النهائي V7
    with open(OUT_ROM, 'wb') as f:
        f.write(rom)

    diff = sum(1 for a, b in zip(orig, rom) if a != b)
    print(f'Total modified bytes: {diff:,} bytes')
    print(f'SUCCESS! Built final ROM: {OUT_ROM}')

if __name__ == '__main__':
    main()
