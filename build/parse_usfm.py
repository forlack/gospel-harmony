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


# \wj marks the words of Jesus *within* a verse — "And he said unto them" sits outside
# it. The boundaries are carried through as sentinels so the reader can colour only the
# speech; a whole-verse flag would redden the surrounding narration too.
WJ_OPEN, WJ_CLOSE = '\u0001', '\u0002'


def clean(s):
    s = re.sub(r'\\f\s.*?\\f\*', '', s, flags=re.S)      # footnotes
    s = re.sub(r'\\x\s.*?\\x\*', '', s, flags=re.S)      # cross-references
    s = re.sub(r'\\\+?wj\*', WJ_CLOSE, s)                # close before open: \wj is a
    s = re.sub(r'\\\+?wj\b\s*', WJ_OPEN, s)              # prefix of \wj*
    # strip Strong's tagging, keep the word. \+w is the nested form used inside \wj
    s = re.sub(r'\\\+?w\s([^|\\]*?)(\|[^\\]*?)?\\\+?w\*', r'\1', s)
    s = re.sub(r'\\\+?[a-z]+[0-9]*\*?', '', s)           # any remaining markers
    s = s.replace('¶', ' ')                         # KJV paragraph pilcrows
    return re.sub(r'[ \t]+', ' ', s).strip()


def balance_wj(s):
    """Close any span left open at the end of a verse, and open one left dangling.

    A quotation can run across a verse boundary, so each verse must stand alone.
    """
    if WJ_OPEN not in s and WJ_CLOSE not in s:
        return s
    # a close with no opener before it: the quotation began in an earlier verse
    if WJ_CLOSE in s and (WJ_OPEN not in s or s.index(WJ_CLOSE) < s.index(WJ_OPEN)):
        s = WJ_OPEN + s
    if s.count(WJ_OPEN) > s.count(WJ_CLOSE):
        s = s + WJ_CLOSE
    return s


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

    out = {}
    for k, v in verses.items():
        if not v['text']:
            continue                      # exists only as a footnoted variant
        v['text'] = balance_wj(v['text'])
        v['wj'] = WJ_OPEN in v['text']
        out[k] = v
    return out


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
