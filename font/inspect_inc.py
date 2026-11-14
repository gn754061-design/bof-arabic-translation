import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc', 'r', encoding='utf-8') as f:
    text = f.read()

entries = re.findall(r'(gUnknown_[0-9A-Fa-f]{8}):\s*\n((?:\s*\.string\s+"[^"]*"\s*\n)+)', text)
print('Total entries matched in story.inc:', len(entries))
for label, s in entries[:5]:
    print('---', label, '---')
    print(s.strip())
