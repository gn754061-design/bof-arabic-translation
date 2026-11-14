import sys, re
sys.stdout.reconfigure(encoding='utf-8')
lines = open('C:/Users/reva4/Desktop/Arabic_BOF_Project/story.inc', 'r', encoding='utf-8', errors='ignore').readlines()

# Search for english / weird words
patterns = [
    r'HP', r'AP', r'GP', r'EXP',
    r'روبوت', r'هلام', r'عديمي', r'سأقللك', r'سيربط', r'أصيبت الكارثة',
    r'سيبقي أماننا', r'أشرتم النار', r'يا هلام', r'لم حتى تجمد',
    r'لا تبحث أكثر', r'العلاج لا يبدو', r'العلاج أعادني',
    r'تأخذ مخاطرة', r'الهواء العادم', r'أنت لا تزال قويا',
    r'المرأة العجوز', r'نكبر جميعا', r'لا تخدعي', r'لا تخدع',
    r'أغني', r'العالم مدين لك', r'محاربين، اذهب', r'قلبت الطاولة',
    r'ليس لدي ندم', r'إلى اللقاء'
]

for pat in patterns:
    matches = []
    for i, l in enumerate(lines):
        if re.search(pat, l):
            matches.append((i+1, l.strip()))
    if matches:
        print(f'Pattern "{pat}": {len(matches)} matches')
        for idx, text in matches[:2]:
            print(f'   {idx}: {text}')
