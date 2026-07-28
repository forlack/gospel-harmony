#!/usr/bin/env python3
"""Recover verse-level parallelism from the PDF's table geometry.

The harmony's TOC only says which passages belong to an event. The four-column tables
say more: each table *row* is a parallel group, so the cells of one row are parallel to
each other verse-group by verse-group.

Approach, using word coordinates from `pdftotext -bbox-layout`:
  * an event begins at the word "Event" followed by its number;
  * the header row (MATTHEW / MARK / LUKE / JOHN) fixes that table's column x-ranges;
  * every English row is followed by the same text in Greek, so the Greek bands are
    reliable row separators;
  * verse references (\\d+:\\d+) inside an English band are assigned to a column by x.

Output: data/rows.json — {event_id: [ {gospel: [refs...]}, ... ]}
"""
import re, json, collections

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
GREEK = re.compile(r'[Ͱ-Ͽἀ-῿]')
REF = re.compile(r'^(\d{1,3}):(\d{1,3})$')
GOSPEL = {'MATTHEW': 'MAT', 'MARK': 'MRK', 'LUKE': 'LUK', 'JOHN': 'JHN'}
ORDER = ['MAT', 'MRK', 'LUK', 'JHN']


def load_known(path='data/events.json'):
    """{event_id: {'MAT','MRK',...}} — which gospels each event actually contains."""
    try:
        return {e['id']: set(e['refs']) for e in json.load(open(path))}
    except FileNotFoundError:
        return {}


KNOWN = load_known()


def load_pages(path='pg-bbox.xml'):
    pages, cur = [], None
    for line in open(path, encoding='utf-8'):
        if '<page ' in line:
            cur = []; pages.append(cur); continue
        m = WORD.search(line)
        if m and cur is not None:
            cur.append((float(m.group(1)), float(m.group(2)), float(m.group(3)),
                        float(m.group(4)), m.group(5)))
    return pages


def lines_of(page, tol=4.0):
    """Group a page's words into visual lines by y, each sorted left to right."""
    out = []
    for w in sorted(page, key=lambda w: (w[1], w[0])):
        if out and abs(w[1] - out[-1][0]) <= tol:
            out[-1][1].append(w)
        else:
            out.append((w[1], [w]))
            continue
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in out]


# headings are inconsistent in the source: "Event 1.", "Event: 15:", "Event 34 :" ...
EVENT_HEAD = re.compile(r'^Event\W{0,3}(\d{1,3})\b')


def event_starts(pages):
    """-> [(page_index, y, event_number)] in document order."""
    starts = []
    for pi, page in enumerate(pages):
        for y, ws in lines_of(page):
            m = EVENT_HEAD.match(' '.join(w[4] for w in ws))
            if m:
                starts.append((pi, y, int(m.group(1))))
    return starts


def columns_from_header(pages, pi, ey, want=None, limit=3):
    """Find this event's header row and derive its column x-ranges.

    `ey` is the y of the event heading: lines above it on the start page belong to the
    *previous* event's table, whose header would otherwise be picked up instead.
    `want` is the set of gospels the event is known to contain, used to reject a header
    that clearly belongs to a neighbouring table.
    """
    for p in range(pi, min(pi + limit, len(pages))):
        for y, ws in lines_of(pages[p]):
            if p == pi and y < ey:
                continue
            found = [(w[4], w[0]) for w in ws if w[4] in GOSPEL]
            if not found or len({n for n, _ in found}) != len(found):
                continue
            codes = {GOSPEL[n] for n, _ in found}
            if want and not (codes & want):
                continue
            cols = sorted(((GOSPEL[n], x) for n, x in found), key=lambda t: t[1])
            spans = []
            for i, (code, x) in enumerate(cols):
                right = cols[i + 1][1] - 6 if i + 1 < len(cols) else 10_000
                spans.append((code, x - 6, right))
            return spans, p, y
    return None, None, None


def extract(pages):
    ordered = event_starts(pages)
    rows_by_event = {}

    for idx, (pi, ey, ev) in enumerate(ordered):
        nxt = ordered[idx + 1] if idx + 1 < len(ordered) else (len(pages), 0, None)
        spans, hp, hy = columns_from_header(pages, pi, ey, KNOWN.get(ev))
        if not spans:
            continue

        rows, cur, seen_greek, started = [], collections.defaultdict(list), False, False
        for p in range(pi, min(nxt[0] + 1, len(pages))):
            for y, ws in lines_of(pages[p]):
                if p == pi and y < ey:
                    continue                      # content above this event's heading
                if p == nxt[0] and y >= nxt[1]:
                    continue                      # the next event has begun
                if p == hp and y <= hy:
                    continue                      # skip the header row itself
                greek = sum(1 for w in ws if GREEK.search(w[4]))
                if greek and greek >= max(1, len(ws) // 3):
                    seen_greek = True             # inside the Greek echo of this row
                    continue
                if seen_greek and started:        # Greek band ended -> new table row
                    if cur:
                        rows.append(dict(cur))
                    cur = collections.defaultdict(list)
                    started = False
                seen_greek = False
                for w in ws:
                    if not REF.match(w[4]):
                        continue
                    x = w[0]
                    for code, lo, hi in spans:
                        if lo <= x < hi:
                            if w[4] not in cur[code]:
                                cur[code].append(w[4])
                            started = True
                            break
        if cur:
            rows.append(dict(cur))
        rows = [r for r in rows if r]
        if rows:
            rows_by_event[ev] = rows
    return rows_by_event


if __name__ == '__main__':
    pages = load_pages()
    rows = extract(pages)
    json.dump(rows, open('data/rows.json', 'w'), separators=(',', ':'))
    multi = {e: r for e, r in rows.items() if any(len(x) > 1 for x in r)}
    print(f'events with rows: {len(rows)}  of which multi-gospel rows: {len(multi)}')
    print(f'total rows: {sum(len(r) for r in rows.values())}')
    for ev in (1, 15, 30):
        if ev in rows:
            print(f'\nevent {ev}: {len(rows[ev])} rows')
            for r in rows[ev][:6]:
                print('  ', {k: v for k, v in sorted(r.items(), key=lambda kv: ORDER.index(kv[0]))})
