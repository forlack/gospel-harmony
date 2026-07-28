#!/usr/bin/env python3
"""Parse gospel USFM into verse-level JSON, for each translation we carry."""
import re, json, os

# code -> (directory, filename suffix, display name, short label)
# Order here is the order they appear in the app's translation picker.
# Two translations, deliberately: the traditional text and one modern counterpart.
# WEB is available (web-usfm/) but sits too close to BSB to be worth a third column —
# add it back with one line here if you ever want it.
TRANSLATIONS = {
    'KJV': ('kjv-usfm', 'eng-kjv', 'King James Version (1769)', 'KJV'),
    'BSB': ('bsb-usfm', 'engbsb',  'Berean Standard Bible', 'BSB'),
}
GOSPELS = {'MAT': '70-MAT', 'MRK': '71-MRK', 'LUK': '72-LUK', 'JHN': '73-JHN'}
NAMES = {'MAT': 'Matthew', 'MRK': 'Mark', 'LUK': 'Luke', 'JHN': 'John'}


def clean(s):
    s = re.sub(r'\\f\s.*?\\f\*', '', s, flags=re.S)      # footnotes
    s = re.sub(r'\\x\s.*?\\x\*', '', s, flags=re.S)      # cross-references
    # strip Strong's tagging, keep the word. \+w is the nested form used inside \wj
    s = re.sub(r'\\\+?w\s([^|\\]*?)(\|[^\\]*?)?\\\+?w\*', r'\1', s)
    s = re.sub(r'\\\+?[a-z]+[0-9]*\*?', '', s)           # any remaining markers
    s = s.replace('¶', ' ')                         # KJV paragraph pilcrows
    return re.sub(r'\s+', ' ', s).strip()


def parse_book(path):
    """-> {'3:16': {'text':…, 'wj':bool, 'poetry':bool}}

    Walks the structural markers in document order rather than line by line. A verse's
    text runs until the next \\v or \\c and freely crosses \\q/\\p marker lines, so a
    line-oriented parse silently drops the continuation lines of poetry.
    """
    raw = open(path, encoding='utf-8-sig').read()
    verses, ch, cur, poetic = {}, 0, None, False

    toks = list(re.finditer(r'\\(c|v|q\d?|p|m|nb|b)\b[ \t]*(\d*)', raw))
    for i, t in enumerate(toks):
        kind, num = t.group(1), t.group(2)
        body = raw[t.end(): toks[i + 1].start() if i + 1 < len(toks) else len(raw)]

        if kind == 'c':
            ch, cur, poetic = int(num), None, False
            continue
        if kind == 'v':
            cur = f'{ch}:{int(num)}'
            verses.setdefault(cur, {'text': '', 'wj': False, 'poetry': poetic})
        elif kind.startswith('q'):
            poetic = True
            if cur:                       # a \q line continuing the current verse
                verses[cur]['poetry'] = True
        else:                             # \p \m \nb \b — prose resumes
            poetic = False

        if cur and body.strip():
            text = clean(body)
            if text:
                v = verses[cur]
                v['text'] = (v['text'] + ' ' + text).strip()
                if '\\wj' in body:
                    v['wj'] = True

    # verses that exist only as a footnoted variant carry no body text
    return {k: v for k, v in verses.items() if v['text']}


out = {}
for code, (d, suffix, full, short) in TRANSLATIONS.items():
    if not os.path.isdir(d):
        print(f'skip {code}: {d}/ not present'); continue
    books = {}
    for g, prefix in GOSPELS.items():
        books[g] = parse_book(os.path.join(d, f'{prefix}{suffix}.usfm'))
    out[code] = {'code': code, 'name': full, 'short': short, 'books': books}
    print(f'{code:4} ' + '  '.join(f'{g}:{len(books[g])}' for g in GOSPELS)
          + f'  total {sum(len(b) for b in books.values())}')

json.dump(out, open('data/verses.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'wrote data/verses.json  {os.path.getsize("data/verses.json")//1024} KB'
      f'  ({len(out)} translations)')
