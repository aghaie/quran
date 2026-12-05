"""فهرستِ عبارت‌های کمیاب، برای پیوندیابی (TECHNIQUES ۶۷، ۶۹)
  python3 scripts/rarephrase.py 10        → همهٔ عبارت‌های ۲ تا ۸ واژه‌ایِ سوره که در ۲ تا ۴ آیهٔ قرآن‌اند (فقط بلندترین‌ها)
  python3 scripts/rarephrase.py 10 --sura → کدام سوره‌ها با این سوره هم‌عبارت‌اند: شمارِ آیه‌های سوره که عبارتِ ≥۳ واژه‌ایِ کمیاب (≤۳ آیه)
                                            با سورهٔ دیگر دارند، و انتظار از روی پرپیوندیِ هر دو سوره (نه طول؛ ردیهٔ ۰۱۰)
فقط نامزد می‌دهد؛ شمارِ هر ادعا با qtool.py x. ‹انتظار› هم‌موضوعی را کم نمی‌کند؛ عبارت از روی وقف هم می‌گذرد."""
import collections, re, sys
from qtool import Q
C = re.compile('[ۖۗۚۙۘۛ۞۩]')
T = {}
for k, v in Q.items():
    w = C.sub(' ', v).replace('﻿', '').split()
    T[k] = w[4:] if k[1] == 1 and k[0] != 1 and w[:2] == ['بسم', 'الله'] else w

def grams(lo, hi):
    D = collections.defaultdict(set)
    for k, w in T.items():
        for n in range(lo, hi + 1):
            for i in range(len(w) - n + 1): D[' '.join(w[i:i + n])].add(k)
    return D

def phrases(s):
    by = collections.defaultdict(list)
    for g, v in grams(2, 8).items():
        if 2 <= len(v) <= 4 and any(k[0] == s for k in v): by[frozenset(v)].append(g)
    rows = []
    for v, gs in by.items():
        rows.append((sorted(v, key=lambda k: (k[0] != s, k)), [g for g in gs if not any(g != h and f' {g} ' in f' {h} ' for h in gs)]))
    return sorted(rows)

def suras(s):
    A = collections.defaultdict(set)  # (سوره، سورهٔ دیگر) → آیه‌های پیوندخورده
    for g, v in grams(3, 3).items():
        if 2 <= len(v) <= 3:
            for a in v:
                for b in v:
                    if a[0] != b[0]: A[a[0], b[0]].add(a)
    deg = collections.Counter()  # پرپیوندیِ هر سوره، نه درازایش: سورهٔ پرعبارت با همه پیوندِ زیاد دارد
    for (x, o), vs in A.items(): deg[o] += len(vs)
    tot, rest = sum(len(v) for (x, o), v in A.items() if x == s), sum(deg.values()) - deg[s]
    return [(len(v) / (tot * deg[o] / rest), o, len(v), tot * deg[o] / rest) for (x, o), v in A.items() if x == s]

if __name__ == '__main__':
    s = int(sys.argv[1])
    if '--sura' in sys.argv:
        for r, o, n, e in sorted(suras(s), key=lambda x: -x[2])[:15]: print(f'سورهٔ {o}: {n} آیه، انتظار {e:.1f}، نسبت {r:.1f}')
    else:
        for v, mx in phrases(s): print(' '.join(f'{a}:{b}' for a, b in v), '|', ' ~ '.join(mx))
