import os

path = r'C:\Users\reva4\Desktop\Arabic_BOF_Project\ar_glyphs_v6.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Replace ch + 'ا' with ch + 'ب'
old_ini1 = "RESHAPER.reshape(ch + 'ا')"
new_ini1 = "RESHAPER.reshape(ch + 'ب')"
assert old_ini1 in text, "old_ini1 not found"
text = text.replace(old_ini1, new_ini1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated probe successfully!')
