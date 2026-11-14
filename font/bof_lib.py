#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bof_lib — مكتبة مشتركة لأدوات ترجمة Breath of Fire GBA (Normmatt/bof)
تحليل ملفات .inc، حماية العلامات {..}، تحقق لغوي، ونداء النماذج الذكية."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

STRING_RE = re.compile(r'^(\s*)\.(string|asciz|ascii)\s+"((?:\\.|[^"\\])*)"(.*)$')
LABEL_RE = re.compile(r'^([A-Za-z_.$][A-Za-z0-9_.$]*)\s*:')
MARKER_RE = re.compile(r'\{[^{}]*\}')
SOFT_MARKERS = {'NEW', 'END', 'WAIT', 'PAUSE', 'CLEAR'}
HARAKAT_RE = re.compile(r'[\u064B-\u065F\u0670]')

# الأرقام الهندية/الفارسية ممنوعة — خط اللعبة (charmap.txt) يدعم 0-9 اللاتينية فقط.
# أي «٥٠٠٠» تُعاد تلقائيًا إلى «5000» قبل التخزين والعرض.
DIGIT_MAP = {
    '\u0660': '0', '\u0661': '1', '\u0662': '2', '\u0663': '3', '\u0664': '4',
    '\u0665': '5', '\u0666': '6', '\u0667': '7', '\u0668': '8', '\u0669': '9',
    '\u06F0': '0', '\u06F1': '1', '\u06F2': '2', '\u06F3': '3', '\u06F4': '4',
    '\u06F5': '5', '\u06F6': '6', '\u06F7': '7', '\u06F8': '8', '\u06F9': '9',
    '\u066B': '.', '\u066C': ',',
}
AR_DIGIT_RE = re.compile('[\u0660-\u0669\u06F0-\u06F9\u066B\u066C]')

ESCAPES = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"', '0': '\0'}


def die(msg, code=1):
    print('[خطأ] %s' % msg)
    raise SystemExit(code)


def load_json(path, default):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except Exception as e:
        die('تعذر قراءة %s: %s' % (path, e))


def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write('\n')


def unescape(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i + 1]
            if n in ESCAPES:
                out.append(ESCAPES[n]); i += 2; continue
        out.append(c); i += 1
    return ''.join(out)


def escape(s):
    return (s.replace('\\', '\\\\').replace('"', '\\"')
             .replace('\n', '\\n').replace('\t', '\\t')
             .replace('\r', '\\r').replace('\0', '\\0'))


def latinize_digits(s):
    """يحوّل الأرقام الهندية (٥٠٠٠) إلى لاتينية (5000) — خط اللعبة لا يعرض إلا اللاتينية."""
    if not AR_DIGIT_RE.search(s):
        return s
    return AR_DIGIT_RE.sub(lambda m: DIGIT_MAP[m.group(0)], s)


def is_ar_char(c):
    return '\u0600' <= c <= '\u06FF'


def is_arabic_text(s):
    return any(is_ar_char(c) for c in s)


def arabic_letters(s):
    return [c for c in s if '\u0621' <= c <= '\u064A' or c == '\u0640']


def strip_markers(text):
    return MARKER_RE.sub('', text)


def norm_ar(s):
    return re.sub(r'\s+', ' ', s.replace('\u0640', '')).strip()


def load_lexicon(path, glossary):
    words = set()
    try:
        with open(path, encoding='utf-8') as f:
            for ln in f:
                w = ln.strip()
                if w:
                    words.add(w)
    except FileNotFoundError:
        pass
    for v in glossary.values():
        for tok in v.split():
            if len(arabic_letters(tok)) >= 2:
                words.add(tok)
    return words


def segment(word, lexicon):
    n = len(word)
    if n < 4:
        return None
    best = [None] * (n + 1)
    best[0] = []
    for i in range(1, n + 1):
        for j in range(i - 1, -1, -1):
            if best[j] is None:
                continue
            cand = word[j:i]
            if cand in lexicon and len(cand) >= 2:
                opt = best[j] + [cand]
                if best[i] is None:
                    best[i] = opt
                else:
                    key_new = (len(opt), -len(opt[0]))
                    key_old = (len(best[i]), -len(best[i][0]))
                    if key_new < key_old:
                        best[i] = opt
    res = best[n]
    if res and len(res) >= 2:
        return res
    return None


# ============================ تحليل ملفات .inc ============================

class Entry:
    __slots__ = ('label', 'lines')

    def __init__(self, label):
        self.label = label
        self.lines = []  # (lineno, indent, directive, raw_content, tail)


class IncDoc:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            data = f.read()
        self.had_bom = data.startswith(b'\xef\xbb\xbf')
        text = data.decode('utf-8-sig' if self.had_bom else 'utf-8', errors='replace')
        self.crlf = '\r\n' in text
        self.lines = text.split('\n')
        self.entries = []
        self.line_map = {}
        current = None
        label = None
        for i, ln in enumerate(self.lines, 1):
            lm = LABEL_RE.match(ln)
            if lm:
                label = lm.group(1)
                current = None
                continue
            sm = STRING_RE.match(ln)
            if sm:
                if current is None:
                    current = Entry(label)
                    self.entries.append(current)
                item = (i, sm.group(1), sm.group(2), sm.group(3), sm.group(4))
                current.lines.append(item)
                self.line_map[i] = current
                current = current

    def entry_text(self, entry):
        return ''.join(unescape(it[3]) for it in entry.lines)

    def replaced_lines(self, entry, new_text):
        """يعيد سطور .string جديدة لنص عربي بديل (يحترم بنية الأسطر \\n)."""
        indent = entry.lines[0][1] if entry.lines else '    '
        rows = new_text.split('\n')
        if rows and rows[-1] == '':
            rows.pop()
        out = {}
        for k, row in enumerate(rows):
            content = row + ('\n' if k < len(rows) - 1 else '')
            out[k] = '%s.string "%s"' % (indent, escape(content))
        return out

    def render(self, replacements):
        """replacements: {lineno: new_raw_line أو None للحذف} — يبني الملف كاملًا."""
        out = []
        for i, ln in enumerate(self.lines, 1):
            val = replacements.get(i, ln)
            if val is None:
                continue
            out.append(val)
        return '\n'.join(out)


# ============================ التحقق اللغوي ============================

def marker_multiset(text, soft=False):
    counts = {}
    for m in MARKER_RE.finditer(text):
        tok = m.group(0)
        name = tok[1:-1].strip()
        base = name.split()[0] if name else name
        if soft and base in SOFT_MARKERS:
            continue
        counts[tok] = counts.get(tok, 0) + 1
    return counts


def count_marker(text, name):
    return len(re.findall(r'\{%s[^}]*\}' % name, text))


def latin_runs(text):
    vis = strip_markers(text)
    return re.findall(r'[A-Za-z]+', vis)


def validate(en_text, ar_text, cfg, lexicon, strict_names=True):
    """يعيد (ok, fixes, issues) — fixes = نص مصحح تلقائيًا إن أمكن."""
    issues = []
    # 0) تصحيحات صامتة: الأرقام الهندية ← لاتينية، ونزع التشكيل (قاعدتا الدستور 4 و8)
    ar = latinize_digits(ar_text)
    ar = HARAKAT_RE.sub('', ar)
    # 1) العلامات الصعبة: تطابق تام
    if marker_multiset(en_text) != marker_multiset(ar):
        issues.append('علامات {..} ناقصة أو متغيرة — يجب نسخها حرفيًا')
    # 2) {NEW} و{END}
    if count_marker(en_text, 'NEW') != count_marker(ar, 'NEW'):
        issues.append('عدد {NEW} يختلف عن الأصل')
    if bool(count_marker(en_text, 'END')) != bool(count_marker(ar, 'END')):
        issues.append('حالة {END} تختلف عن الأصل')
    # 3) أسطر \\n
    if ar.count('\n') > en_text.count('\n'):
        issues.append('عدد أسطر \\n أكبر من الأصل (%d > %d)'
                      % (ar.count('\n'), en_text.count('\n')))
    # 4) فساد ترميز
    if '???' in ar or '\ufffd' in ar:
        issues.append('علامات فساد ترميز (؟؟؟)')
    # 5) تشكيل — يُنزع تلقائيًا أعلاه (لا يبقى منه شيء)
    # 6) لاتيني مسموح فقط
    allowed = set(cfg.get('keep_words', []))
    bad_latin = [w for w in latin_runs(ar)
                 if w not in allowed and len(w) > 1]
    if bad_latin:
        issues.append('بقايا إنجليزية: %s' % '، '.join(sorted(set(bad_latin))[:6]))
    # 7) عربية فعلًا — إلا إذا كانت كل الكلمات اللاتينية مسموحة (قوائم Yes/No، نوتات موسيقية)
    if not is_arabic_text(strip_markers(ar)):
        if re.search(r'[A-Za-z]', strip_markers(en_text)) and bad_latin:
            issues.append('لا يحتوي حروفًا عربية')
    # 8) كلمات مدموجة
    fixed = ar
    max_run = int(cfg.get('max_arabic_run_names' if strict_names else 'max_arabic_run_story',
                          7 if strict_names else 9))
    for run in re.findall(r'[\u0621-\u064A]{%d,}' % (max_run + 1), fixed):
        if run in lexicon:
            continue
        seg = segment(run, lexicon)
        if seg:
            fixed = fixed.replace(run, ' '.join(seg))
    if fixed != ar:
        ar = fixed
    else:
        for run in re.findall(r'[\u0621-\u064A]{%d,}' % (max_run + 1), ar):
            if run in lexicon:
                continue
            issues.append('كلمة مدموجة طويلة: «%s»' % run[:24])
            break
    ok = not issues
    return ok, ar, issues


# ============================ النموذج الذكي ============================

def _llm_raw(user, system, llm_cfg):
    import time
    delays = [0, int(llm_cfg.get('retry_wait_1', 8)), int(llm_cfg.get('retry_wait_2', 25))]
    last_err = None
    for attempt in range(3):
        if delays[attempt]:
            time.sleep(delays[attempt])
        try:
            if llm_cfg.get('transport', 'zai-cli') == 'zai-cli':
                if not shutil.which('z-ai'):
                    return None, 'أمر z-ai غير متوفر'
                fd, tmp = tempfile.mkstemp(suffix='.json')
                os.close(fd)
                try:
                    cmd = ['z-ai', 'chat', '-p', user, '-s', system, '-o', tmp]
                    r = subprocess.run(cmd, capture_output=True,
                                       timeout=int(llm_cfg.get('timeout_sec', 120)))
                    if r.returncode != 0:
                        last_err = 'فشل z-ai: %s' % r.stderr.decode('utf-8', 'replace')[:160]
                        continue
                    with open(tmp, encoding='utf-8') as f:
                        data = json.load(f)
                finally:
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
            else:
                base = (llm_cfg.get('base_url') or '').rstrip('/')
                key = os.environ.get(llm_cfg.get('api_key_env', 'OPENAI_API_KEY'), '')
                payload = json.dumps({
                    'model': llm_cfg.get('model', ''),
                    'temperature': llm_cfg.get('temperature', 0.2),
                    'messages': [{'role': 'system', 'content': system},
                                 {'role': 'user', 'content': user}],
                }).encode('utf-8')
                req = urllib.request.Request(
                    base + '/chat/completions', data=payload,
                    headers={'Content-Type': 'application/json',
                             'Authorization': 'Bearer ' + key})
                with urllib.request.urlopen(req, timeout=int(llm_cfg.get('timeout_sec', 120))) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
            return (data['choices'][0]['message']['content'] or ''), None
        except subprocess.TimeoutExpired:
            last_err = 'انتهت مهلة النموذج'
        except Exception as e:
            last_err = 'خطأ اتصال بالنموذج: %s' % e
    return None, last_err


def build_system_prompt(cfg, glossary):
    lines = [cfg.get('rules_text', ''), '']
    lines.append('مصطلحات معتمدة إلزامية (استخدم المقابل حرفيًا عند ورود المصدر):')
    for k in sorted(glossary):
        lines.append('- %s ← %s' % (k, glossary[k]))
    lines.append('')
    lines.append('ممنوع ترجمة هذه الكلمات (تبقى لاتينية كما هي): %s'
                 % '، '.join(cfg.get('keep_words', [])))
    lines.append('أعد JSON فقط بدون أي شرح: {"المعرف": "الترجمة العربية", ...}')
    return '\n'.join(lines)


def llm_batch(items, cfg, glossary, feedback_extra=None):
    """items: {id: en_text} — يعيد {id: ar_text} أو يرفع RuntimeError."""
    system = build_system_prompt(cfg, glossary)
    if feedback_extra:
        system += '\n\nتنبيهات إلزامية من الفحص السابق:\n' + feedback_extra
    user = json.dumps(items, ensure_ascii=False, indent=1)
    raw, err = _llm_raw(user, system, cfg.get('llm', {}))
    if err:
        raise RuntimeError(err)
    raw = sanitize_json_escapes(raw)
    start, end = raw.find('{'), raw.rfind('}')
    if start < 0 or end <= start:
        raise RuntimeError('رد النموذج ليس JSON')
    parsed = json.loads(raw[start:end + 1])
    return {str(k): str(v) for k, v in parsed.items()}


JSON_BAD_ESC_RE = re.compile(r'\\(?![\\"/bfnrt]|u[0-9a-fA-F]{4})')


def sanitize_json_escapes(raw):
    """يصلح تسلسلات الهروب غير الصحيحة في رد النموذج — كأن يكتب \\ن بدل \\n.
    أي شرطة مائلة ليس بعدها هروب JSON صالح تعمل كخط جديد."""
    if not raw:
        return raw
    return JSON_BAD_ESC_RE.sub(lambda m: '\\n', raw)


def clean_reply_text(t):
    t = (t or '').strip()
    t = re.sub(r'^```[a-z]*\s*', '', t)
    t = re.sub(r'\s*```$', '', t)
    t = t.strip().strip('`"«»').strip()
    # ملاحظة: العلامات {..} تبقى كما هي — التحقق هنا يقارنها مع الأصل (يختلف عن أداة art.py)
    t = latinize_digits(t)
    return t


def llm_single(en_text, cfg, glossary, feedback=None):
    system = build_system_prompt(cfg, glossary)
    user = json.dumps({'x': en_text}, ensure_ascii=False)
    if feedback:
        user += '\n\nملاحظة تصحيحية: ' + feedback
    raw, err = _llm_raw(user, system, cfg.get('llm', {}))
    if err:
        return None, err
    raw = sanitize_json_escapes(raw)
    start, end = raw.find('{'), raw.rfind('}')
    try:
        parsed = json.loads(raw[start:end + 1])
        return str(list(parsed.values())[0]), None
    except Exception:
        return None, 'رد غير مفهوم'


# ============================ كشف المداخل القابلة للترجمة ============================

def is_keep_entry(en_text, cfg):
    """مدخل يُترك كما هو (أرقام GP، أكواد صماء، Dummy، نص بلا كلمات لاتينية قابلة للترجمة)."""
    vis = strip_markers(en_text).strip()
    if vis == '':
        return True
    if re.fullmatch(r'\d+GP', vis):
        return True
    if vis in set(cfg.get('keep_words', [])):
        return True
    if not re.search(r'[A-Za-z]', vis):
        return True
    return False
