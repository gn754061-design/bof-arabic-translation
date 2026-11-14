#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bof_translate — أداة ترجمة Breath of Fire (Normmatt/bof) إلى العربية

الأوضاع:
  check     فحص ملفات text/arabic مقابل text/english (ناقص/مدموج/فساد ترميز/بقايا إنجليزية/أرقام هندية)
  missing   سرد المداخل غير المترجمة في ملف (للتوكيد على وكيلك المحلي)
  genfile   توليد نسخة عربية كاملة لملف أسماء/أوصاف (يحافظ على المؤشرات والبنية)
  story     ترجمة دفعة متابعة من story.inc بعد label محدد
  fixdigits تحويل الأرقام الهندية (٥٠٠٠) إلى لاتينية (5000) في ملفات text/arabic في مكانها

أمثلة:
  python bof_translate.py check --en text/english --ar text/arabic
  python bof_translate.py missing --en text/english --file story.inc --after gUnknown_08191749 --count 60
  python bof_translate.py genfile --en text/english --ar-out text/arabic --file enemy_names.inc
  python bof_translate.py story --en text/english --after gUnknown_08191749 --count 80 --out part.inc
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bof_lib import (IncDoc, die, load_json, save_json, load_lexicon, validate, segment,
                     is_keep_entry, llm_batch, llm_single, clean_reply_text,
                     strip_markers, is_arabic_text, norm_ar, latin_runs,
                     latinize_digits, AR_DIGIT_RE,
                     HARAKAT_RE, MARKER_RE)

KIT_DIR = os.path.dirname(os.path.abspath(__file__))


def pick_cfg(args):
    cfg = load_json(args.config or os.path.join(KIT_DIR, 'constitution.json'), {})
    if not cfg:
        die('ملف الدستور غير موجود')
    glossary = load_json(args.glossary or os.path.join(KIT_DIR, 'glossary.json'), {})
    lexicon = load_lexicon(args.wordlist or os.path.join(KIT_DIR, 'wordlist_ar.txt'), glossary)
    return cfg, glossary, lexicon


def llm_ready(cfg, args):
    if args.no_llm:
        return False
    llm = cfg.get('llm', {})
    if not llm.get('enabled'):
        return False
    if llm.get('transport', 'zai-cli') == 'zai-cli':
        import shutil
        if not shutil.which('z-ai'):
            print('[تنبيه] z-ai غير متوفر — سأعمل بلا نموذج (قاموس فقط).')
            return False
        return True
    return bool(llm.get('base_url') and llm.get('model'))


# ============================ genfile / story ============================

def translate_entries(doc, entries, en_texts, cfg, glossary, lexicon, use_llm,
                      strict_names, batch_size=20, cache_path=None):
    """يعيد ({label: ar_text}, [{label, issues, en}]) — مع ذاكرة استئناف."""
    import time
    results, flags = {}, []
    cache = load_json(cache_path, {}) if cache_path else {}
    keep = {e.label: t for e, t in zip(entries, en_texts) if is_keep_entry(t, cfg)}
    results.update(keep)
    todo = [(e.label, t) for e, t in zip(entries, en_texts)
            if not is_keep_entry(t, cfg)]
    for lid, ar in cache.items():
        results[lid] = ar
    items = [(l, t) for l, t in todo if l not in cache]
    print('  مداخل للترجمة: %d (مخزّنة سابقًا: %d)' % (len(items), len(cache)))
    # أولًا: القاموس المباشر للمداخل ذات السطر الواحد — بلا أي نداء API
    from bof_lib import MARKER_RE
    by_label = {e.label: e for e in entries}
    still = []
    gloss_hits = 0
    for lid, t in items:
        e = by_label.get(lid)
        key = strip_markers(t).strip()
        if e is not None and len(e.lines) == 1 and key in glossary:
            cand = glossary[key] + ''.join(MARKER_RE.findall(t))
            ok, ar2, issues = validate(t, cand, cfg, lexicon, strict_names)
            if ok:
                results[lid] = ar2
                cache[lid] = ar2
                gloss_hits += 1
                continue
        still.append((lid, t))
    if gloss_hits:
        print('  من القاموس مباشرة: %d' % gloss_hits)
        if cache_path:
            save_json(cache_path, cache)
    items = still
    fb = None
    i = 0
    pace = float(cfg.get('llm', {}).get('pace_sec', 4))
    while i < len(items):
        chunk = dict(items[i:i + batch_size])
        got = {}
        if use_llm:
            try:
                got = llm_batch(chunk, cfg, glossary, fb)
                fb = None
            except Exception as e:
                print('  [تنبيه] دفعة فشلت (%s) — محاولة ثانية...' % str(e)[:70])
                try:
                    got = llm_batch(chunk, cfg, glossary, None)
                except Exception as e2:
                    print('  [تنبيه] فشلت نهائيًا (%s) — ستُستكمل في تشغيل لاحق' % str(e2)[:70])
                    got = {}
        chunk_ok = 0
        for lid, en_text in chunk.items():
            ar = clean_reply_text(got.get(lid, ''))
            if ar:
                ok, ar2, issues = validate(en_text, ar, cfg, lexicon, strict_names)
            else:
                ok, ar2, issues = False, '', ['لم يصل رد']
            if not ok and ar and use_llm:
                t, err = llm_single(en_text, cfg, glossary,
                                    '؛ '.join(issues) or None)
                if t:
                    ok, ar2, issues = validate(en_text, t, cfg, lexicon, strict_names)
                    if ok:
                        ar2 = t
            if ok:
                results[lid] = ar2
                cache[lid] = ar2
                chunk_ok += 1
            else:
                results[lid] = en_text  # الأمان أولًا: نبقي الإنجليزية
                flags.append({'label': lid, 'en': en_text,
                              'cand': ar, 'issues': issues})
        if cache_path and chunk_ok:
            save_json(cache_path, cache)
        done = min(i + batch_size, len(items))
        print('  ترجم %d/%d (نجحت %d)' % (done, len(items), chunk_ok))
        i += batch_size
        if i < len(items) and use_llm:
            time.sleep(pace)
    return results, flags


def emit_file(doc, entries, results, out_path):
    repl = {}
    for e in entries:
        ar = results.get(e.label)
        if ar is None:
            continue
        rows = doc.replaced_lines(e, ar)
        for k, raw in rows.items():
            if k < len(e.lines):
                repl[e.lines[k][0]] = raw
            else:
                repl[e.lines[-1][0]] = raw
        for j in range(len(rows), len(e.lines)):
            repl[e.lines[j][0]] = None  # حذف أسطر إنجليزية زائدة
    text = doc.render(repl)
    if doc.had_bom:
        text = '\ufeff' + text
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def do_genfile(args):
    cfg, glossary, lexicon = pick_cfg(args)
    use_llm = llm_ready(cfg, args)
    en_path = os.path.join(args.en, args.file)
    doc = IncDoc(en_path)
    print('الملف: %s — مداخل: %d' % (args.file, len(doc.entries)))
    en_texts = [doc.entry_text(e) for e in doc.entries]
    cache_path = os.path.join(KIT_DIR, '.cache_%s.json' % args.file)
    results, flags = translate_entries(doc, doc.entries, en_texts, cfg, glossary,
                                       lexicon, use_llm, strict_names=True,
                                       cache_path=cache_path)
    out_path = os.path.join(args.ar_out, args.file)
    emit_file(doc, doc.entries, results, out_path)
    print('كُتب: %s' % out_path)
    if flags:
        rp = out_path + '.review.json'
        save_json(rp, flags)
        print('يحتاج مراجعتك: %d — التفاصيل: %s' % (len(flags), rp))
        for f in flags[:12]:
            print('  [%s] %s' % (f['label'], '؛ '.join(f['issues'])[:90]))


def do_story(args):
    cfg, glossary, lexicon = pick_cfg(args)
    use_llm = llm_ready(cfg, args)
    doc = IncDoc(os.path.join(args.en, 'story.inc'))
    labels = [e.label for e in doc.entries]
    try:
        start = labels.index(args.after) + 1
    except ValueError:
        die('لم أجد label: %s في story.inc' % args.after)
    sel = doc.entries[start:start + args.count]
    if not sel:
        print('لا شيء بعد %s' % args.after)
        return
    print('الدفعة: من %s إلى %s (%d مدخلًا)' % (sel[0].label, sel[-1].label, len(sel)))
    if getattr(args, 'trans', None):
        trans = load_json(args.trans, {})
        results, flags = {}, []
        for e in sel:
            t = doc.entry_text(e)
            if e.label in trans:
                ok, ar2, issues = validate(t, trans[e.label], cfg, lexicon, False)
                if ok:
                    results[e.label] = ar2
                else:
                    results[e.label] = t
                    flags.append({'label': e.label, 'en': t, 'cand': trans[e.label],
                                  'issues': issues})
            else:
                results[e.label] = t
                flags.append({'label': e.label, 'en': t, 'cand': '',
                              'issues': ['لا توجد ترجمة في ملف --trans']})
        en_texts = None
    else:
        en_texts = [doc.entry_text(e) for e in sel]
    if en_texts is not None:
        cache_path = os.path.join(KIT_DIR, '.cache_story.json')
        results, flags = translate_entries(doc, sel, en_texts, cfg, glossary,
                                           lexicon, use_llm, strict_names=False,
                                           batch_size=15, cache_path=cache_path)
    # إخراج: نسخ نطاق الأسطر الأصلي مع استبدال المحتوى
    first_line = sel[0].lines[0][0]
    # اجعل البداية من سطر .global إن وُجد قبل label
    start_line = first_line
    for j in range(first_line - 2, max(first_line - 4, 0), -1):
        ln = doc.lines[j - 1] if j - 1 < len(doc.lines) else ''
        if '.global' in ln or (sel[0].label and sel[0].label + ':' in ln):
            start_line = j
        else:
            break
    last_line = sel[-1].lines[-1][0]
    repl = {}
    for e in sel:
        ar = results.get(e.label, '')
        rows = doc.replaced_lines(e, ar)
        for k, raw in rows.items():
            if k < len(e.lines):
                repl[e.lines[k][0]] = raw
            else:
                repl[e.lines[-1][0]] = raw
        for j in range(len(rows), len(e.lines)):
            repl[e.lines[j][0]] = None  # حذف أسطر إنجليزية زائدة
    out_lines = []
    for i in range(start_line, last_line + 1):
        val = repl.get(i, doc.lines[i - 1])
        if val is None:
            continue
        out_lines.append(val)
    text = '\n'.join(out_lines) + '\n'
    with open(args.out, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('كُتب: %s' % args.out)
    if flags:
        rp = args.out + '.review.json'
        save_json(rp, flags)
        print('يحتاج مراجعتك: %d — التفاصيل: %s' % (len(flags), rp))


# ============================ check / missing ============================

def do_check(args):
    cfg, glossary, lexicon = pick_cfg(args)
    files = sorted(set(os.listdir(args.en)) & set(os.listdir(args.ar)))
    files = [f for f in files if f.endswith('.inc')]
    if args.file:
        files = [f for f in files if f == args.file]
    grand = 0
    for fn in files:
        en = IncDoc(os.path.join(args.en, fn))
        ar = IncDoc(os.path.join(args.ar, fn))
        en_map = {e.label: e for e in en.entries}
        ar_map = {e.label: e for e in ar.entries}
        missing = [l for l in en_map if l not in ar_map]
        extra = [l for l in ar_map if l not in en_map]
        leftover, merged, moji, harakat, hindu = [], [], [], [], []
        for l, e in ar_map.items():
            t = ar.entry_text(e)
            vis = strip_markers(t)
            if re.search(r'[A-Za-z]{2,}', vis):
                words = [w for w in latin_runs(t)
                         if w not in set(cfg.get('keep_words', [])) and len(w) > 1]
                if words:
                    leftover.append((l, sorted(set(words))[:4]))
            if ('???' in t or '\ufffd' in t) and '???' not in en.entry_text(en_map[l]):
                moji.append(l)
            if HARAKAT_RE.search(t):
                harakat.append(l)
            if AR_DIGIT_RE.search(vis):
                hindu.append(l)
            # الكلمات المدموجة: العتبة حسب نوع الملف، والعلامات {..} تُعدّ فواصل
            mr = int(cfg.get('max_arabic_run_story' if fn == 'story.inc' else 'max_arabic_run_names',
                             9 if fn == 'story.inc' else 7))
            vis_runs = MARKER_RE.sub(' ', t)
            for run in re.findall(r'[\u0621-\u064A]{%d,}' % (mr + 1), vis_runs):
                if run in lexicon or segment(run, lexicon):
                    continue
                merged.append((l, run[:16]))
                break
        n = len(missing) + len(leftover) + len(merged) + len(moji) + len(extra) + len(hindu)
        grand += n
        print('--- %s ---' % fn)
        print('مداخل: en=%d ar=%d | ناقص: %d | زائد: %d | بقايا إنجليزية: %d | مدموج: %d | فساد ترميز: %d | تشكيل: %d | أرقام هندية: %d'
              % (len(en_map), len(ar_map), len(missing), len(extra),
                 len(leftover), len(merged), len(moji), len(harakat), len(hindu)))
        for l in missing[:6]:
            print('  ناقص: %s' % l)
        for l, w in leftover[:6]:
            print('  بقايا [%s]: %s' % (l, '، '.join(w)))
        for l in moji[:6]:
            print('  فساد ترميز [%s] — يجب إعادة الترجمة' % l)
        for l, r in merged[:6]:
            print('  مدموج [%s]: «%s»' % (l, r))
        for l in hindu[:6]:
            print('  أرقام هندية [%s] — شغّل: python bof_translate.py fixdigits --ar text/arabic' % l)
    print('=== مجموع الملاحظات: %d ===' % grand)


def do_missing(args):
    doc = IncDoc(os.path.join(args.en, args.file))
    labels = [e.label for e in doc.entries]
    start = (labels.index(args.after) + 1) if args.after in labels else 0
    out = []
    for e in doc.entries[start:start + args.count]:
        out.append('%s\n%s' % (e.label, doc.entry_text(e)))
    text = ('\n\n'.join(out) + '\n') if out else ''
    if args.out:
        with open(args.out, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        print('كُتب: %s (%d مدخلًا)' % (args.out, len(out)))
    else:
        print(text)


def do_fixdigits(args):
    """تحويل الأرقام الهندية إلى لاتينية في ملفات عربية في مكانها — الخط يدعم اللاتينية فقط."""
    ar_dir = args.ar
    files = [args.file] if args.file else sorted(
        f for f in os.listdir(ar_dir) if f.endswith('.inc'))
    total = 0
    for fn in files:
        path = os.path.join(ar_dir, fn)
        doc = IncDoc(path)
        repl = {}
        hits = set()
        for e in doc.entries:
            for (lineno, indent, directive, raw, tail) in e.lines:
                new_raw = latinize_digits(raw)
                if new_raw != raw:
                    repl[lineno] = '%s.%s "%s"%s' % (indent, directive, new_raw, tail)
                    hits.add(e.label)
        if repl:
            text = doc.render(repl)
            if doc.had_bom:
                text = '\ufeff' + text
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
        total += len(hits)
        print('%s: %s' % (fn, ('صُحّح %d مدخلًا (٥٠٠٠ ← 5000)' % len(hits)) if hits else 'نظيف'))
    print('=== مجموع التصحيحات: %d ===' % total)


def main():
    ap = argparse.ArgumentParser(prog='bof_translate')
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--config', help='ملف الدستور')
        p.add_argument('--glossary', help='القاموس')
        p.add_argument('--wordlist', help='قائمة الكلمات')
        p.add_argument('--no-llm', action='store_true')

    p = sub.add_parser('check')
    p.add_argument('--en', required=True)
    p.add_argument('--ar', required=True)
    p.add_argument('--file')
    common(p)

    p = sub.add_parser('missing')
    p.add_argument('--en', required=True)
    p.add_argument('--file', required=True)
    p.add_argument('--after', default='')
    p.add_argument('--count', type=int, default=50)
    p.add_argument('--out')
    common(p)

    p = sub.add_parser('genfile')
    p.add_argument('--en', required=True)
    p.add_argument('--ar-out', required=True)
    p.add_argument('--file', required=True)
    common(p)

    p = sub.add_parser('story')
    p.add_argument('--en', required=True)
    p.add_argument('--after', required=True)
    p.add_argument('--count', type=int, default=80)
    p.add_argument('--out', required=True)
    p.add_argument('--trans', help='ملف JSON {label: نص عربي} بدل النموذج الذكي')
    common(p)

    p = sub.add_parser('fixdigits')
    p.add_argument('--ar', required=True, help='مجلد الملفات العربية')
    p.add_argument('--file', help='ملف واحد بدل المجلد كله')
    common(p)

    args = ap.parse_args()
    if args.cmd == 'check':
        do_check(args)
    elif args.cmd == 'missing':
        do_missing(args)
    elif args.cmd == 'genfile':
        do_genfile(args)
    elif args.cmd == 'story':
        do_story(args)
    elif args.cmd == 'fixdigits':
        do_fixdigits(args)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
