#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ar_glyphs_v6.py — الخط العربي النقطي الكامل v6 لمشروع Breath of Fire (GBA)
المصدر: arabic-console-8x16.psfu (خط كونسول عربي نقطي قياسي دقيق 8×16).
يحتوي على كافة أشكال الحروف العربية (منفصل، بداية، وسط، نهاية + روابط لا) بدون أي دمج مشوه.
- لا وجود للزوائد (+) قبل الـ التعريف: اللام في أول الكلمة (U+FEDF) لها كودها المستقل بدون وصلة يمنى.
- كافة حالات حرف الغين (U+FECD منفصل، U+FECF بداية، U+FED0 وسط، U+FECE نهاية) ممثلة بدقة.
- كافة حالات حرف العين (U+FEC9 منفصل، U+FECB بداية، U+FECC وسط، U+FECA نهاية) ممثلة بدقة.
- كل شكل له رمز مستقل تماماً من نطاق الرموز الحرة المتاحة في الروم (125 شكلاً من أصل 126 رمزاً متاحاً).
"""
import os, struct, sys
sys.stdout.reconfigure(encoding='utf-8')
import arabic_reshaper

RESHAPER = arabic_reshaper.ArabicReshaper(
    configuration={'delete_harakat': True, 'support_ligatures': True})

ISO_ONLY = list('اأإآءدذرزوؤىة')
DUAL = list('بتثجحخسشصضطظعغفقكلمنهيئ')

# ---------------------------------------------------------------- خط الكونسول العربي النقطي القياسي 8×16 (PSF2)
_PSF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arabic-console-8x16.psfu")
_PSF_DATA = open(_PSF_PATH, "rb").read() if os.path.exists(_PSF_PATH) else b""
_PSF_MAP = {}

if _PSF_DATA:
    _magic, _ver, _hdrsize, _flags, _length, _charsize, _height, _width = struct.unpack("<IIIIIIII", _PSF_DATA[:32])
    _uni_start = _hdrsize + _length * _charsize
    _uni_data = _PSF_DATA[_uni_start:]
    _pos, _gidx = 0, 0
    while _pos < len(_uni_data) and _gidx < _length:
        while _pos < len(_uni_data):
            _b = _uni_data[_pos]
            if _b == 0xFF:
                _pos += 1
                break
            if _b < 0x80: _l = 1
            elif (_b & 0xE0) == 0xC0: _l = 2
            elif (_b & 0xF0) == 0xE0: _l = 3
            elif (_b & 0xF8) == 0xF0: _l = 4
            else: _l = 1
            _cb = _uni_data[_pos:_pos+_l]
            _pos += _l
            try:
                for _c in _cb.decode("utf-8"):
                    _PSF_MAP[ord(_c)] = _gidx
            except:
                pass
        _gidx += 1

def _render16(cp):
    if not _PSF_DATA:
        return None
    idx = _PSF_MAP.get(cp)
    if idx is None:
        return ["........"] * 16
    hdrsize = struct.unpack("<I", _PSF_DATA[8:12])[0]
    g_bytes = _PSF_DATA[hdrsize + idx*16 : hdrsize + (idx+1)*16]
    rows = ["".join("#" if (g_bytes[y] & (1 << (7-x))) else "." for x in range(8)) for y in range(16)]
    return rows

def _render8(cp):
    g16 = _render16(cp)
    if not g16: return None
    def or_rows(*row_indices):
        res = list('........')
        for idx in row_indices:
            if 0 <= idx < 16:
                for col in range(8):
                    if g16[idx][col] == '#':
                        res[col] = '#'
        return ''.join(res)
    return [
        or_rows(0, 1, 2, 3, 4), # Row 0: high dots (ث top dot, ش, ف, ق, hamza)
        or_rows(5, 6),          # Row 1: upper dots (ت, ن, خ, غ)
        or_rows(7),             # Row 2: top of letter body
        or_rows(8),             # Row 3: mid letter body
        or_rows(9),             # Row 4: lower letter body
        or_rows(10),            # Row 5: BASELINE (strictly row 10 to ensure 100% connection!)
        or_rows(11, 12, 13),    # Row 6: lower dots (ب, ي, ج) & upper descender
        or_rows(14, 15)         # Row 7: deep descender tails
    ]

# ---------------------------------------------------------------- تجميع كافة الأشكال العربية المطلوبة
def _build_ordered_forms():
    ordered = []
    seen = set()

    def add(cp):
        if cp is not None and cp not in seen and cp in _PSF_MAP:
            seen.add(cp)
            ordered.append(cp)

    # ترتيب الحروف حسب التردد والأهمية لتقع الأشكال الشائعة في البداية
    FREQ = 'الميرونهتبسعفكجشحقدأزطظخصضثغذةىؤئآإء'
    for ch in FREQ:
        # منفصل
        add(ord(RESHAPER.reshape(ch)[0]))
        if ch in DUAL:
            # بداية
            add(ord(RESHAPER.reshape(ch + 'ب')[0]))
            # وسط
            s = RESHAPER.reshape('ب' + ch + 'ب')
            if len(s) == 3: add(ord(s[1]))
        # نهاية
        s = RESHAPER.reshape('ب' + ch)
        if s and ord(s[-1]) != ord(ch):
            add(ord(s[-1]))

    # روابط لام-ألف
    for t in ('لا', 'لأ', 'لإ', 'لآ'):
        add(ord(RESHAPER.reshape(t)[0]))
        s = RESHAPER.reshape('ب' + t)
        if s: add(ord(s[-1]))

    return ordered

ORDERED_FORMS = _build_ordered_forms()
NEEDED = set(ORDERED_FORMS)
MERGE = {}  # لا دمج — كل شكل له رمزه المستقل تماماً

# ---------------------------------------------------------------- جدول الرموز
# الرموز الحرة المتاحة: من 0x7E إلى 0xFD مع استثناء 0xEF (.) و 0xF0 (-) لعلامات الترقيم
def build_free_list():
    return [c for c in range(0x7E, 0xFE) if c not in (0xEF, 0xF0)]

def build_code_map():
    free = build_free_list()
    assert len(ORDERED_FORMS) <= len(free), f"Forms {len(ORDERED_FORMS)} > Free {len(free)}"
    return {cp: free[i] for i, cp in enumerate(ORDERED_FORMS)}

CP2CODE = build_code_map()
CODE2CP = {v: k for k, v in CP2CODE.items()}

# ---------------------------------------------------------------- بناء مصفوفات الرسوم
def _build_art():
    art16, art8, missing = {}, {}, []
    for cp, code in CP2CODE.items():
        g16 = _render16(cp)
        g8 = _render8(cp)
        if g16 is None:
            missing.append((hex(cp), hex(code), '16'))
            g16 = ['........'] * 16
        if g8 is None:
            missing.append((hex(cp), hex(code), '8'))
            g8 = ['........'] * 8
        art16[code] = g16
        art8[code] = g8
    return art16, art8, missing

ART16, ART8, MISSING = _build_art()

# ---------------------------------------------------------------- علامات الترقيم والأحرف اللاتينية
PUNCT = {'؟': 0x46, '?': 0x46, '!': 0x45, '،': 0x63, ',': 0x63, '.': 0xEF,
         ':': 0x64, '"': 0x65, '؛': 0x68, ';': 0x68, '-': 0xF0,
         '(': 0x65, ')': 0x66, '[': 0x65, ']': 0x66, '«': 0x65, '»': 0x66}
LATIN = {}
for i, ch in enumerate('0123456789'):
    LATIN[ch] = 0x20 + i
for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
    LATIN[ch] = 0x2A + i
for i, ch in enumerate('abcdefghijklmnopqrstuvwxyz'):
    LATIN[ch] = 0x48 + i
LATIN.update({'/': 0x44, '>': 0x47, '<': 0x44, "'": 0x62, '&': 0x67, '\\': 0x44,
              '+': 0xF0, '=': 0xF0, '%': 0x02, '*': 0x02, '~': 0xF0, '_': 0xF0})

def shape_line(line):
    """سطر نصي عربي/مختلط -> قائمة أكواد بالترتيب المنطقي السليم."""
    out = []
    shaped = RESHAPER.reshape(line)
    for ch in shaped:
        cp = ord(ch)
        if cp == 0xFDF2:      # لفظ الجلالة ﷲ -> ا ل ل ه
            for c2 in '\uFE8D\uFEDF\uFEE0\uFEEA':
                code = _code_of(ord(c2))
                if code: out.append(code)
            continue
        if ch == ' ' or cp == 0x0640: # space or tatweel
            out.append(0x02)
            continue
        if ch in PUNCT:
            out.append(PUNCT[ch])
            continue
        if ch in LATIN:
            out.append(LATIN[ch])
            continue
        code = _code_of(cp)
        if code is not None:
            out.append(code)
    return out

def _code_of(cp):
    if cp in CP2CODE:
        return CP2CODE[cp]
    # Fallback for unmapped characters
    return 0x02

def text_to_bytes(text, rtl=False):
    """نص متعدد الأسطر -> بايتات جاهزة للروم (افتراضياً LTR المعتمد لمحرك اللعبة)."""
    lines = text.split('\n')
    parts = []
    for i, ln in enumerate(lines):
        codes = shape_line(ln)
        if rtl:
            codes = list(reversed(codes))
        parts.append(bytes(codes))
        if i < len(lines) - 1:
            parts.append(b'\x03')
    return b''.join(parts) + b'\x00'

if __name__ == '__main__':
    print(f'Total forms mapped: {len(CP2CODE)} / {len(build_free_list())} available codes')
    print(f'Missing renders: {len(MISSING)}')
    for t in ('افيق ايها المحارب!', 'اللغة', 'عربي'):
        codes = shape_line(t)
        print(f'{t} -> {" ".join(f"{c:02X}" for c in codes)}')
