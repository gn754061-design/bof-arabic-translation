import sys
sys.stdout.reconfigure(encoding='utf-8')
lines = open('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc', 'r', encoding='utf-8', errors='ignore').readlines()
terms_to_find = ['سعير', 'هلام', 'عمدة', 'العمدة', 'ضوئي', 'الضوئي', 'المظلم', 'حجرا', 'عديمي', 'سأقللك', 'سيربط']
for term in terms_to_find:
    matches = [f'{i+1}: {l.strip()}' for i, l in enumerate(lines) if term in l]
    print(f'Term "{term}": {len(matches)} occurrences')
    for m in matches[:3]:
        print('  ', m)
