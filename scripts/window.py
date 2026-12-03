"""آزمونِ پنجره: آیا جفتِ ادعاشده برای یک بخش واقعاً بهترین جفتِ آن در کلِ قرآن است؟ (TECHNIQUES ۵۵، ۵۷)
  python3 scripts/window.py 4:107-129                 عبارت: هر پنجرهٔ ۲۱آیه‌ای در برابرِ بخش، ده پنجرهٔ برتر
  python3 scripts/window.py 4:107-129 --vs 58:1-22    همان + امتیاز و رتبهٔ جفتِ ادعاشده
  python3 scripts/window.py 5:36-49 --root --w 9      ریشه: شمارِ ریشه‌های کمیابِ (≤۳۰ آیه) مشترک
  گزینه‌ها: --w N اندازهٔ پنجره (۲۱) · --k N «کمیاب» = در ≤N آیهٔ قرآن (عبارت: ۲؛ ریشه: ۳۰) · --top N
  python3 scripts/window.py test
روش (همان ردیه‌های ۰۰۴ و ۰۰۵، که هر بار از نو نوشته می‌شد):
- عبارت: متن بی‌نشانهٔ وقف و بی‌بسمله؛ همزه/ى/ة یکسان؛ «و/ف»ِ آغازِ واژه‌های بلندتر از ۳ حرف برداشته. پیوند = ۱/۲/۳-gram
  که در کلِ قرآن در ≤k آیه آمده. امتیازِ پنجره = شمارِ آیه‌های بخش که با آن پنجره پیوند دارند.
- ریشه: امتیازِ پنجره = شمارِ ریشه‌های ≤k آیه که هم در بخش‌اند هم در پنجره.
- پنجره = هر w آیهٔ پیوسته در یک سوره، بی‌هم‌پوشانی با بخش. سورهٔ کوتاه‌تر از w در توزیع نیست، مگر با --vs.
خوانش: جفتِ ادعاشده را با صدکِ ۹۹ و با پنجره‌های بالاتر از خودش بسنج؛ و از سوی دیگر هم بزن (بخش و جفت را جابه‌جا کن).
اگر پنجره‌ای بی‌ربط همان امتیاز را دارد، یافته «تنها جفت» نیست."""
import collections, sys
from qtool import Q, norm, words

def toks(t): return [x[1:] if len(x) > 3 and x[0] in 'وف' else x for x in map(norm, words(t))]

def phrase_links(k):
    G = collections.defaultdict(set)
    for v, t in Q.items():
        w = toks(t)
        for n in (1, 2, 3):
            for i in range(len(w) - n + 1): G[' '.join(w[i:i + n])].add(v)
    return {g: vs for g, vs in G.items() if 2 <= len(vs) <= k}

def root_links(k):
    from swords import ROOTV
    return {r: vs for r, vs in ROOTV.items() if 2 <= len(vs) <= k}

def rng(x):
    s, r = x.split(':'); lo, hi = (r.split('-') + [r])[:2]
    return [(int(s), a) for a in range(int(lo), int(hi) + 1) if (int(s), a) in Q]

def run(target, w=21, k=None, root=False, vs=None, top=10, quiet=False):
    T = set(rng(target)); L = root_links(k or 30) if root else phrase_links(k or 2)
    hit = collections.defaultdict(lambda: collections.defaultdict(set))  # آیهٔ بیرونی → کلید (آیهٔ بخش یا ریشه) → عبارت‌ها
    for g, vsx in L.items():
        ts = vsx & T
        if not ts: continue
        for v in vsx - T:
            for t in ([g] if root else ts): hit[v][t].add(g)
    def score(vl):
        keys = collections.defaultdict(set)
        for v in vl:
            for t, gs in hit.get(v, {}).items(): keys[t] |= gs
        return len(keys), keys
    size = collections.Counter(s for s, _ in Q); W = []
    for s, n in size.items():
        for a in range(1, n - w + 2):
            vl = [(s, a + i) for i in range(w)]
            if not T & set(vl): W.append((score(vl)[0], s, a))
    W.sort(reverse=True); sc = sorted(x[0] for x in W)
    pc = lambda p: sc[min(len(sc) - 1, int(p * len(sc)))]
    out = {'n': len(W), 'pct': (pc(.5), pc(.95), pc(.99)), 'top': W[:top]}
    if vs:
        v, keys = score(rng(vs)); out['vs'] = (v, sum(1 for x in W if x[0] > v)); out['vs_keys'] = keys
    if quiet: return out
    unit = 'ریشهٔ مشترک' if root else 'آیهٔ بخش با پیوند'
    print(f'# بخش {target} ({len(T)} آیه) · {"ریشه" if root else "عبارت"} ≤{k or (30 if root else 2)} آیه · پنجرهٔ {w} آیه · {len(W)} پنجره · امتیاز = {unit}')
    print(f'میانه / صدکِ ۹۵ / ۹۹ = {out["pct"][0]} / {out["pct"][1]} / {out["pct"][2]}')
    seen = []
    for v, s, a in W:
        if len(seen) >= top or v == 0: break
        if any(s == s2 and abs(a - a2) < w for s2, a2 in seen): continue   # فقط بهترین پنجره از هر خوشهٔ هم‌پوشان
        seen.append((s, a)); keys = score([(s, a + i) for i in range(w)])[1]
        print(f'{v}  {s}:{a}-{a + w - 1}  ' + ('، '.join(sorted(keys)) if root else '؛ '.join(f'{t[0]}:{t[1]} «{min(gs, key=lambda g: -len(g))}»' for t, gs in sorted(keys.items()))))
    if vs:
        v, above = out['vs']; keys = out['vs_keys']
        print(f'جفتِ ادعاشده {vs}: امتیاز {v} · {above} پنجره بالاتر از آن · ' + ('، '.join(sorted(keys)) if root else '؛ '.join(f'{t[0]}:{t[1]} «{min(gs, key=lambda g: -len(g))}»' for t, gs in sorted(keys.items()))))
    return out

def test():
    o = run('2:228-282', vs='4:19-39', quiet=True)       # ردیهٔ ۰۰۵: ۴۲۵۴ پنجره، ۰/۳/۵، ۴:۱۹–۳۹ = ۷
    print('عبارت', o['n'], o['pct'], o['vs'])
    assert abs(o['n'] - 4254) <= 60 and o['pct'][0] == 0 and abs(o['vs'][0] - 7) <= 1, o
    o = run('5:36-49', w=9, root=True, vs='2:79-87', quiet=True)   # ردیهٔ ۰۰۵: ۵۳۶۱ پنجره، ۰/۲/۳، ۲:۷۹–۸۷ اول با ۵ ریشه
    print('ریشه', o['n'], o['pct'], o['vs'], sorted(o['vs_keys']))
    assert o['vs'][0] == 5 and o['vs'][1] == 0 and set(o['vs_keys']) == {'ثمن', 'خزي', 'شري', 'فدي', 'قفو'}, o
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == 'test': test()
    else:
        opt = lambda f, d=None: (a[a.index(f) + 1] if f in a else d)
        run(a[0], w=int(opt('--w', 21)), k=int(opt('--k')) if opt('--k') else None, root='--root' in a, vs=opt('--vs'), top=int(opt('--top', 10)))
