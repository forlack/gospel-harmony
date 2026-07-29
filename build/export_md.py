#!/usr/bin/env python3
"""Markdown export — lead account first, parallel accounts collapsed beneath it.

Usage: export_md.py [n_events] [translation]
"""
import json, sys, os

H = json.load(open('data/harmony.json'))
EVENTS, META = H['events'], H['meta']
n = int(sys.argv[1]) if len(sys.argv) > 1 else len(EVENTS)
tr = sys.argv[2] if len(sys.argv) > 2 else META['base']
NAMES = {'MAT': 'Matthew', 'MRK': 'Mark', 'LUK': 'Luke', 'JHN': 'John'}
full = next((t['name'] for t in META['translations'] if t['code'] == tr), tr)


def passage(acct):
    parts = []
    for v in acct['verses']:
        txt = v['t'].get(tr)
        if txt:
            # \u0001/\u0002 delimit the words of Jesus; markdown has no red letter
            txt = txt.replace('\u0001', '').replace('\u0002', '')
        parts.append(f"<sup>{v['v']}</sup> " + (txt if txt else f"_(not in {tr})_"))
    return ' '.join(parts) + "\n"


def refs(acct):
    return ', '.join(acct['display'])


out = ["# A Harmony of the Gospels\n",
       f"_Text: {full} ({tr}), public domain. Event order after R. M. Sutherland, "
       "*A Four-column Parallel and Chronological Harmony of the Gospels* (2020), "
       "used with acknowledgment._\n"]

for e in EVENTS[:n]:
    a = e['accounts'].get(e['lead'])
    out.append(f"\n## {e['id']}. {e['title']}\n")
    if not a:
        out.append(f"_No gospel text — {e['rawRefs']}_\n")
        continue
    others = [c for c in e['order'] if c != e['lead']]
    tail = (" — also in " + ', '.join(f"{NAMES[c]} {refs(e['accounts'][c])}" for c in others)
            if others else " — only account")
    out.append(f"**{NAMES[e['lead']]} {refs(a)}** · lead{tail}\n")
    out.append(passage(a))
    for c in others:
        oa = e['accounts'][c]
        out.append(f"\n<details><summary>{NAMES[c]} {refs(oa)}</summary>\n")
        out.append(passage(oa))
        out.append("</details>\n")

suffix = f"-first{n}" if n < len(EVENTS) else ""
fn = f"harmony-{tr.lower()}{suffix}.md"
open(fn, 'w', encoding='utf-8').write('\n'.join(out))
print(f"wrote {fn}  {os.path.getsize(fn)//1024} KB  ({n} events, {tr})")
