import sys, os, json

p = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(p, 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = '# ---------------------------------------------------------------- الرسوم اليدوية (جولدن صن Fresh)'
end_marker = '# ---------------------------------------------------------------- جدول الرموز'

idx_start = content.find(start_marker)
idx_end = content.find(end_marker)
assert idx_start != -1, 'start not found'
assert idx_end != -1, 'end not found'

lines = [
    '# ---------------------------------------------------------------- الرسوم النقطية اليدوية (1-بكسل فائق الوضوح)',
    'import bof_pixel_font',
    '',
    'def _resolve_key(cp):',
    '    import unicodedata',
    '    name = unicodedata.name(chr(cp), "")',
    '    frm = "iso"',
    '    if "INITIAL" in name: frm = "ini"',
    '    elif "MEDIAL" in name: frm = "med"',
    '    elif "FINAL" in name: frm = "fin"',
    '',
    '    if cp in (0xFEFB, 0xFEF5, 0xFEF7, 0xFEF9): return ("لا", "iso")',
    '    if cp in (0xFEFC, 0xFEF6, 0xFEF8, 0xFEFA): return ("لا", "fin")',
    '    if cp == 0xFE81: return ("آ", "iso")',
    '    if cp == 0xFE82: return ("آ", "fin")',
    '    if cp == 0xFE83: return ("أ", "iso")',
    '    if cp == 0xFE84: return ("أ", "fin")',
    '    if cp == 0xFE87: return ("إ", "iso")',
    '    if cp == 0xFE88: return ("إ", "fin")',
    '    if cp == 0xFE85: return ("ؤ", "iso")',
    '    if cp == 0xFE86: return ("ؤ", "fin")',
    '    if cp == 0xFE89: return ("ئ", "iso")',
    '    if cp == 0xFE8A: return ("ئ", "fin")',
    '    if cp == 0xFE8B: return ("ئ", "ini")',
    '    if cp == 0xFE8C: return ("ئ", "med")',
    '    if cp == 0xFE80: return ("ء", "iso")',
    '',
    '    decomp = unicodedata.normalize("NFKD", chr(cp))',
    '    base_ch = decomp[0] if decomp else chr(cp)',
    '    return (base_ch, frm)',
    '',
    'def _render16(cp):',
    '    key = _resolve_key(cp)',
    '    g = bof_pixel_font.GLYPHS.get(key)',
    '    if g is None:',
    '        # fallback',
    '        base_ch, frm = key',
    '        if frm in ("ini", "med"):',
    '            g = bof_pixel_font.GLYPHS.get((base_ch, "ini")) or bof_pixel_font.GLYPHS.get((base_ch, "med"))',
    '        if g is None:',
    '            g = bof_pixel_font.GLYPHS.get((base_ch, "iso")) or bof_pixel_font.GLYPHS.get((base_ch, "fin"))',
    '    return g',
    '',
    'def _render8(cp):',
    '    g16 = _render16(cp)',
    '    if not g16: return None',
    '    return g16[5:13]',
    '',
]

new_section = '\n'.join(lines) + '\n'
updated = content[:idx_start] + new_section + content[idx_end:]
with open(p, 'w', encoding='utf-8') as f:
    f.write(updated)
print('Successfully updated ar_glyphs_v6.py with bof_pixel_font!')
