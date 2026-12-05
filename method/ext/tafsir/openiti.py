#!/usr/bin/env python3
"""تفسیرِ OpenITI (نشانه‌های «### || [s.a]» یا «[s.a-b]») ← JSONL مثلِ fetch.sh: {"s","a","text"}.
بندِ چندآیه‌ای برای هر آیهٔ بازه تکرار می‌شود تا novelty/candidates هر آیه را ببینند.
کاربرد: python3 openiti.py tusi-tibyan.txt ..."""
import json, re, sys
H = re.compile(r'^### \|\| \[(\d+)\.(\d+)(?:-(\d+))?\]')
def clean(t):
    t = re.sub(r'PageV\d+P\d+|ms\d+', ' ', t)
    return re.sub(r'\s+', ' ', t.replace('~~', ' ').replace('# ', ' ')).strip()
for f in sys.argv[1:]:
    out, cur, buf = {}, None, []
    def push():
        if cur:
            s, a, b = cur; t = clean(' '.join(buf))
            for x in range(a, b + 1): out[(s, x)] = (out.get((s, x), '') + ' ' + t).strip()
    for l in open(f, encoding='utf8'):
        m = H.match(l)
        if m: push(); cur, buf = (int(m[1]), int(m[2]), int(m[3] or m[2])), []; continue
        if l.startswith('### |'): push(); cur = None; continue
        if cur: buf.append(l)
    push()
    Q = [tuple(map(int, l.split('|')[:2])) for l in open('../../fix/quran.txt')]
    with open(f.rsplit('.', 1)[0] + '.jsonl', 'w', encoding='utf8') as o:
        for k in Q:
            if k in out: o.write(json.dumps({'s': k[0], 'a': k[1], 'text': out[k]}, ensure_ascii=False) + '\n')
    print(f, f'{sum(k in out for k in Q)}/{len(Q)} آیه')
