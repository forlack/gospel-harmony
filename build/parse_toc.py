import re, json
lines=open('pg-layout.txt',encoding='utf-8').read().split('\n')
start=next(i for i,l in enumerate(lines) if l.startswith('1. Authorial'))
end=next(i for i,l in enumerate(lines) if l.startswith('136. Jesus appears and ascends'))
buf=' '.join(l.strip() for l in lines[start:end+4] if l.strip() and not re.fullmatch(r'\d+',l.strip()))
buf=re.sub(r'\b(\d{1,3})\.(?=[A-Z])', r'\1. ', buf)   # fix "61.Jesus"
chunks=re.split(r'(?=\b\d{1,3}\.\s+[A-Z])',buf)

BOOK={'matthew':'MAT','mathew':'MAT','matthews':'MAT','mat':'MAT','mt':'MAT',
      'mark':'MRK','mk':'MRK','mrk':'MRK',
      'luke':'LUK','lk':'LUK','john':'JHN','jn':'JHN','jhn':'JHN','acts':'ACT'}
def parse_refs(s):
    out={}; cur=None; lastch={}
    for part in re.split(r'[;,]',s):
        part=part.strip()
        m=re.match(r'([1-3]?\s*[A-Za-z]+)\.?\s+(.*)$',part)
        if m and m.group(1).strip().lower().rstrip('.') in BOOK:
            cur=BOOK[m.group(1).strip().lower().rstrip('.')]; rng=m.group(2)
        else:
            rng=part
        if not cur: continue
        for r in re.findall(r'\d+:\d+(?:\s*-\s*\d+(?::\d+)?)?|\d+\s*-\s*\d+|\d+',rng):
            r=re.sub(r'\s+','',r)
            if ':' in r:
                lastch[cur]=r.split(':')[0]
            elif cur in lastch:
                r=f"{lastch[cur]}:{r}"   # "1:6-14,19-34" -> second range inherits ch 1
            else:
                continue
            out.setdefault(cur,[]).append(r)
    return out

events=[]
for c in chunks:
    m=re.match(r'(\d{1,3})\.\s+(.*?)\s*\((.*?)\)\s*(\d{3})',c)
    if not m: continue
    events.append({'id':int(m.group(1)),'title':m.group(2).replace('’',"'").strip(),
                   'refs':parse_refs(m.group(3)),'page':int(m.group(4)),'rawRefs':m.group(3)})
json.dump(events,open('data/events.json','w'),indent=1,ensure_ascii=False)
missing=[i for i in range(1,137) if i not in {e['id'] for e in events}]
print(f"events: {len(events)}  missing: {missing}")
print("no-refs:",[e['id'] for e in events if not e['refs']])
from collections import Counter
print("books:",Counter(b for e in events for b in e['refs']))
