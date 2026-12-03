"""بستهٔ «آزمونِ نشستن»: حکم‌های واژه‌های پرتکرار در نمونه‌ای از آیه‌های سوره‌های هنوز نخوانده.
  python3 scripts/fitpack.py <نخستین سورهٔ نخوانده> <شمارِ بسته> <پیشوندِ خروجی> [فایلِ لِم‌های کنارگذاشته]
هر لِمِ >۳۰ آیه که حکمِ عامِ زنده دارد: همهٔ حکم‌های زنده‌اش (عام و خاص) + ۱۲ آیه با گامِ یکسان از آیه‌های آن لِم در
سوره‌های ≥ سورهٔ داده‌شده (نمونهٔ منظم، نه گزینشی). لِم‌ها به ترتیبِ الفبا میانِ بسته‌ها پخش می‌شوند.
چرا: حکم‌های پرتکرار ۱۲٪ می‌شکنند و هر سوره فقط در آیه‌های خودش می‌آزمایدشان (method/mizan/fit/README.md)."""
import collections, json, sys
from swords import LEM, M, nf
from qtool import Q

def lemmas():
    G = collections.defaultdict(list)
    for l in open(M / 'mizan/verdicts.jsonl', encoding='utf-8'):
        v = json.loads(l) if l.strip() else None
        if not v or v['by'] != 'میزان' or v.get('scope') not in ('عام', 'خاص') or v['label'] in ('رد', 'بیرون از قرآن'): continue
        for k in v.get('lem', []):
            if nf(k) in LEM and len(LEM[nf(k)]['verses']) > 30: G[nf(k)].append(v)
    return {k: vs for k, vs in G.items() if any(v['scope'] == 'عام' and v['label'] != 'ناشناخته' for v in vs)}

def block(k, vs, first):
    xs = sorted(x for x in LEM[k]['verses'] if x[0] >= first)
    if not xs: return ''
    pick = [xs[int(i * len(xs) / 12)] for i in range(12)] if len(xs) > 12 else xs
    out = [f"## {k} (ریشه {LEM[k]['root']}، {len(LEM[k]['verses'])} آیه)"]
    out += [f"حکم ({v['scope']}): {v['reading']}" for v in sorted(vs, key=lambda v: v['scope'] != 'عام')]
    out += [f'- {s}:{a}  {Q[(s, a)]}' for s, a in dict.fromkeys(pick)]
    return '\n'.join(out) + '\n\n'

if __name__ == '__main__':
    first, n, pre = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    skip = {nf(l.split()[1]) for l in open(sys.argv[4], encoding='utf-8') if l.startswith('## ')} if len(sys.argv) > 4 else set()
    L = sorted((k, vs) for k, vs in lemmas().items() if k not in skip)
    for i in range(n):
        open(f'{pre}{i + 1}.md', 'w', encoding='utf-8').write(''.join(block(k, vs, first) for k, vs in L[i::n]))
    print(len(L), 'لِم در', n, 'بسته')
