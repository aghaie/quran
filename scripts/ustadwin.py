"""برای خوانش‌های استاد از یک سوره: خلاصهٔ نمایه + عینِ گفتار در همان زمان، به ترتیبِ ویدئو.
python3 scripts/ustadwin.py 12 [پس=65] → method/ustad/win-012.txt ؛ شمارهٔ هر ردیف (#n) ثابت است (ترتیبِ تاریخ، ویدئو، زمان)."""
import json, glob, re, sys
def sec(t):
    return sum(int(x) * 60**i for i, x in enumerate(reversed(t.split(':')))) if t else 0
def rows(s):
    E = {}
    for d in ('ventries', 'ventries2'):
        for f in sorted(glob.glob(f'method/{d}/*.jsonl')):
            for l in open(f):
                if l.strip(): v = json.loads(l); E[v['id']] = v
    for i, r in json.load(open('youtube/source.json')).items():
        if i in E: E[i]['date'] = r['date']  # تاریخِ سخن، نه تاریخِ انتشارِ کوتاه‌ویدئو
    R = [dict(r, id=v['id'], date=v['date'], title=v['title']) for v in E.values() for r in v['readings'] if re.match(rf'^~?{s}:\d', str(r.get('v', '')))]
    R.sort(key=lambda r: (r['date'], r['id'], sec(r.get('t')), r['v']))
    for n, r in enumerate(R, 1): r['n'] = n
    return R
def lines(vid):
    out = []
    for l in open(f'youtube/merged/{vid}.txt'):
        m = re.match(r'\[(\d+:\d\d:\d\d)\] (.*)', l)
        if m: out.append([sec(m[1]), m[1], m[2].strip(), ''])
        elif out and '⟦اسلاید⟧' in l: out[-1][3] += l.split('⟧', 1)[1].strip() + ' '
    return out
if __name__ == '__main__':
    s = int(sys.argv[1]); after = int(sys.argv[2]) if len(sys.argv) > 2 else 65
    R = rows(s); vids = list(dict.fromkeys(r['id'] for r in R)); o = []
    for v in vids:
        rr = [r for r in R if r['id'] == v]; L = lines(v); o.append(f"\n=== {v} {rr[0]['date']} {rr[0]['title'][:60]}")
        keep = set()
        for r in rr:
            t = sec(r.get('t')); keep |= {i for i, l in enumerate(L) if t - 8 <= l[0] < t + after}
        done = 0
        for i, l in enumerate(L):
            while done < len(rr) and sec(rr[done].get('t')) <= l[0] + 8:
                r = rr[done]; o.append(f"#{r['n']} {r['v']} «{r.get('ar','')[:45]}» {r['reading']}"); done += 1
            if i in keep: o.append(f"[{l[1]}] {l[2]}" + (' {' + ' '.join(re.findall(r'\b12:\d+(?:-\d+)?', l[3])) + '}' if '12:' in l[3] else ''))
        for r in rr[done:]: o.append(f"#{r['n']} {r['v']} {r['reading']}")
    open(f'method/ustad/win-{s:03d}.txt', 'w').write('\n'.join(o) + '\n')
    print(len(R), 'خوانش،', len(vids), 'ویدئو،', len(' '.join(o).split()), 'واژه')
