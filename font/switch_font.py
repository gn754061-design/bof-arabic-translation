import os

path = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

target = "TTF = 'NotoKufiArabic-Regular.ttf'"
replacement = "TTF = 'Arabixel-Basic.ttf'"
assert target in text
text = text.replace(target, replacement)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print('Switched TTF to Arabixel-Basic.ttf')
