import sys
sys.path.insert(0, 'C:/Users/reva4/Desktop/Arabic_BOF_Project')
from ar_glyphs_v6 import shape_line, CP2CODE

enc = shape_line('انهار الفريق!')
print('Shaped codes:', [hex(x) for x in enc])
CODE2CHAR = {v: chr(k) for k, v in CP2CODE.items()}
for x in enc:
    ch = CODE2CHAR.get(x, f'[{hex(x)}]')
    try:
        name = hex(ord(ch))
    except:
        name = '?'
    print(f'{hex(x)}: {ch} (unicode={name})')
