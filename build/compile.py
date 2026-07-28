#!/usr/bin/env python3
"""Join the harmony structure (events + refs) with the verse text of each translation."""
import json, re, os
from collections import Counter

events = json.load(open('data/events.json'))
TR = json.load(open('data/verses.json'))
ORDER = ['MAT', 'MRK', 'LUK', 'JHN']
NAMES = {'MAT': 'Matthew', 'MRK': 'Mark', 'LUK': 'Luke', 'JHN': 'John'}
# Base translation: used to expand verse ranges, to pick the lead account, and as the
# app's default. KJV carries the fullest verse set, so ranges resolve completely and
# verses the other translations footnote instead are still shown (marked "not in WEB").
BASE = 'KJV'
problems = []


def expand(book, rng, ev):
    """'1:1' | '1:1-4' | '4:23-7:29' -> [(chapter, verse), ...]"""
    vs = TR[BASE]['books'].get(book, {})
    m = re.fullmatch(r'(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?', rng)
    if not m:
        problems.append((ev['id'], book, rng, 'unparsed')); return []
    c1, v1 = int(m.group(1)), int(m.group(2))
    c2 = int(m.group(3)) if m.group(3) else c1
    v2 = int(m.group(4)) if m.group(4) else v1
    out = []
    for c in range(c1, c2 + 1):
        avail = sorted(int(k.split(':')[1]) for k in vs if int(k.split(':')[0]) == c)
        if not avail:
            problems.append((ev['id'], book, rng, f'no ch {c}')); continue
        lo = v1 if c == c1 else avail[0]
        hi = v2 if c == c2 else avail[-1]
        out += [(c, v) for v in avail if lo <= v <= hi]
    if not out:
        problems.append((ev['id'], book, rng, 'empty'))
    return out


compiled = []
for ev in events:
    accounts = {}
    for book in ORDER:
        if book not in ev['refs']:
            continue
        verses = []
        for rng in ev['refs'][book]:
            for c, v in expand(book, rng, ev):
                key = f'{c}:{v}'
                # same verse across translations; a translation may lack a disputed verse
                here = {t: TR[t]['books'][book][key]
                        for t in TR if key in TR[t]['books'].get(book, {})}
                text = {t: d['text'] for t, d in here.items()}
                # Style flags are properties of the verse, not of one translation: the KJV
                # source carries \wj but no \q markers, the BSB the reverse. Take each flag
                # from whichever translation actually marks it.
                verses.append({'ref': key, 'c': c, 'v': v, 't': text,
                               'wj': any(d['wj'] for d in here.values()),
                               'poetry': any(d['poetry'] for d in here.values())})
        if verses:
            accounts[book] = {
                'code': book, 'name': NAMES[book],
                'display': ev['refs'][book], 'verses': verses,
                'nVerses': len(verses),
                'nWords': sum(len(x['t'].get(BASE, '').split()) for x in verses)}

    rec = {'id': ev['id'], 'title': ev['title'], 'page': ev['page'],
           'rawRefs': ev['rawRefs'], 'accounts': accounts}
    if accounts:
        lead = max(accounts, key=lambda c: (accounts[c]['nWords'], -ORDER.index(c)))
        rec.update(lead=lead, leadSource='auto',
                   order=[lead] + [c for c in ORDER if c in accounts and c != lead])
    else:
        rec.update(lead=None, leadSource='none', order=[])
    compiled.append(rec)

# hand-picked leads win over the automatic choice
try:
    ov = json.load(open('data/lead-overrides.json'))
    n = 0
    for e in compiled:
        pick = ov.get(str(e['id']))
        if pick and pick in e['accounts']:
            e['lead'], e['leadSource'] = pick, 'manual'
            e['order'] = [pick] + [c for c in ORDER if c in e['accounts'] and c != pick]
            n += 1
    if n:
        print(f'applied {n} manual lead overrides')
except FileNotFoundError:
    pass

# ---- verse-level parallelism recovered from the PDF tables (build/extract_rows.py) ----
# Each table row is one parallel group. Refs are constrained to the verses the event
# actually contains, which discards bleed across page boundaries.
try:
    ROWS = json.load(open('data/rows.json'))
except FileNotFoundError:
    ROWS = {}

linked = 0
for e in compiled:
    raw = ROWS.get(str(e['id']))
    if not raw:
        continue
    known = {c: {v['ref'] for v in a['verses']} for c, a in e['accounts'].items()}
    rows = []
    for r in raw:
        keep = {c: [x for x in refs if x in known.get(c, ())] for c, refs in r.items()}
        keep = {c: v for c, v in keep.items() if v}
        if keep:
            rows.append(keep)
    if not rows:
        continue
    e['rows'] = rows
    # index: "MAT 3:1" -> row number, so a clicked verse can find its parallel group
    idx = {}
    for n, r in enumerate(rows):
        for c, refs in r.items():
            for x in refs:
                idx.setdefault(f'{c} {x}', n)
    for c, a in e['accounts'].items():
        for v in a['verses']:
            v['row'] = idx.get(f'{c} {v["ref"]}')
    linked += 1
print(f'events with verse-level rows: {linked}')

# Narrative divisions, by event range. Boundaries follow the harmony's own turning
# points: the baptism (15), the Sermon on the Mount (29), the journey to Tabernacles
# that leaves Galilee (70), the anointing that opens Passion week (105), the empty
# tomb (130).
SECTIONS = [
    ('Infancy and Preparation',      1,  14),
    ('Early Ministry',              15,  28),
    ('Galilean Ministry',           29,  69),
    ('Judea and Perea',             70, 104),
    ('Passion Week',               105, 129),
    ('Resurrection and Ascension', 130, 136),
]
for e in compiled:
    for name, lo, hi in SECTIONS:
        if lo <= e['id'] <= hi:
            e['section'] = name
            e['sectionStart'] = (e['id'] == lo)
            break

meta = {'translations': [{'code': t, 'name': TR[t]['name'], 'short': TR[t]['short']}
                         for t in TR], 'base': BASE,
        'sections': [{'name': n, 'from': lo, 'to': hi} for n, lo, hi in SECTIONS]}
json.dump({'meta': meta, 'events': compiled}, open('data/harmony.json', 'w'),
          ensure_ascii=False, separators=(',', ':'))

slots = sum(a['nVerses'] for e in compiled for a in e['accounts'].values())
multi = sum(1 for e in compiled if len(e['accounts']) > 1)
gaps = sum(1 for e in compiled for a in e['accounts'].values()
           for v in a['verses'] if len(v['t']) < len(TR))
print(f'events {len(compiled)} | verse-slots {slots} | multi-gospel {multi} '
      f'| single {len(compiled)-multi} | slots missing a translation {gaps}')
print('leads:', Counter(e['lead'] for e in compiled))
print('problems:', len(problems), problems[:8])
print(f'wrote data/harmony.json  {os.path.getsize("data/harmony.json")//1024} KB')
