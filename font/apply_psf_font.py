import sys, os, struct

p = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(p, 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = '# ---------------------------------------------------------------- الرسوم النقطية اليدوية (1-بكسل فائق الوضوح)'
end_marker = '# ---------------------------------------------------------------- جدول الرموز'

idx_start = content.find(start_marker)
idx_end = content.find(end_marker)
assert idx_start != -1, 'start not found'
assert idx_end != -1, 'end not found'

lines = [
    '# ---------------------------------------------------------------- خط الكونسول العربي النقطي القياسي 8×16 (PSF2)',
    'import struct',
    '',
    '_PSF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arabic-console-8x16.psfu")',
    '_PSF_DATA = open(_PSF_PATH, "rb").read() if os.path.exists(_PSF_PATH) else b""',
    '_PSF_MAP = {}',
    '',
    'if _PSF_DATA:',
    '    _magic, _ver, _hdrsize, _flags, _length, _charsize, _height, _width = struct.unpack("<IIIIIIII", _PSF_DATA[:32])',
    '    _uni_start = _hdrsize + _length * _charsize',
    '    _uni_data = _PSF_DATA[_uni_start:]',
    '    _pos, _gidx = 0, 0',
    '    while _pos < len(_uni_data) and _gidx < _length:',
    '        while _pos < len(_uni_data):',
    '            _b = _uni_data[_pos]',
    '            if _b == 0xFF:',
    '                _pos += 1',
    '                break',
    '            if _b < 0x80: _l = 1',
    '            elif (_b & 0xE0) == 0xC0: _l = 2',
    '            elif (_b & 0xF0) == 0xE0: _l = 3',
    '            elif (_b & 0xF8) == 0xF0: _l = 4',
    '            else: _l = 1',
    '            _cb = _uni_data[_pos:_pos+_l]',
    '            _pos += _l',
    '            try:',
    '                for _c in _cb.decode("utf-8"):',
    '                    _PSF_MAP[ord(_c)] = _gidx',
    '            except:',
    '                pass',
    '        _gidx += 1',
    '',
    'def _render16(cp):',
    '    if not _PSF_DATA:',
    '        return None',
    '    idx = _PSF_MAP.get(cp)',
    '    if idx is None:',
    '        return ["........"] * 16',
    '    hdrsize = struct.unpack("<I", _PSF_DATA[8:12])[0]',
    '    g_bytes = _PSF_DATA[hdrsize + idx*16 : hdrsize + (idx+1)*16]',
    '    rows = ["".join("#" if (g_bytes[y] & (1 << (7-x))) else "." for x in range(8)) for y in range(16)]',
    '    return rows',
    '',
    'def _render8(cp):',
    '    g16 = _render16(cp)',
    '    if not g16: return None',
    '    return g16[4:12]',
    '',
]

new_section = '\n'.join(lines) + '\n'
updated = content[:idx_start] + new_section + content[idx_end:]
with open(p, 'w', encoding='utf-8') as f:
    f.write(updated)
print('Successfully updated ar_glyphs_v6.py with standard Arabic console 8x16 font!')
