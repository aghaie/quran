"""نمونهٔ تصادفیِ واژه‌های حکم‌دار در سوره‌های نخوانده، برای سنجشِ interlinear (method/mizan/wordcheck/PLAN.md).
python3 scripts/wordcheck.py [seed] [n] [all]   (all = واژه‌های دستوری هم)
python3 scripts/wordcheck.py surah 64   همهٔ واژه‌های یک سوره با متنِ کاملِ حکم، برای بازخوان
python3 scripts/wordcheck.py dump > a.tsv   خروجیِ کلِ قرآن (نشانی، واژه، معنا، رنگ)؛ یکی پیش از اصلاح، یکی پس از آن
python3 scripts/wordcheck.py diff a.tsv b.tsv   هر تغییر با شمار و یک نمونه؛ پیش از انتشار همه را بخوان"""
import random, re, sys
import interlinear as I
from colorpage import quran, ROOT

if sys.argv[1:2] == ['surah']:
    s, seen = int(sys.argv[2]), {}
    q = quran(s)
    for b, ws in I.surah(s).items():
        print(f'\n## {s}:{b}  {q[b]}')
        for i, g in enumerate(ws, 1):
            n = g['n'] or '(واژهٔ دستوری)'
            if n in seen and g['n']: n = f'همان حکمِ {seen[n]}'
            else: seen[n] = f'{b}:{i}'
            print(f"{b}:{i} {g['a']} = {g['g']} [{g['l'] or '-'}] || {n}")
    sys.exit()
if sys.argv[1:2] == ['dump']:
    V = I.load()
    for s in range(1, 115):
        for b, ws in I.surah(s, V).items():
            for i, w in enumerate(ws, 1): print(f"{s}:{b}:{i}\t{w['a']}\t{w['g']}\t{w['l']}")
    sys.exit()
if sys.argv[1:2] == ['diff']:
    C, ex = {}, {}
    for a, b in zip(*(open(f, encoding='utf-8') for f in sys.argv[2:4]), strict=True):
        (r, w, g, l), (r2, w2, h, m) = a.rstrip('\n').split('\t'), b.rstrip('\n').split('\t')
        assert (r, w) == (r2, w2), ('متنِ عربی عوض شده', r, w, w2)
        if (g, l) != (h, m): C[g, h, l, m] = C.get((g, h, l, m), 0) + 1; ex[g, h, l, m] = f'{r} {w}'
    print(sum(C.values()), 'تغییر')
    for k, n in sorted(C.items(), key=lambda x: -x[1]): print(n, ex[k], '|', k[0], '→', k[1], '' if k[2] == k[3] else f'[{k[2]}→{k[3]}]')
    sys.exit()
ALL = 'all' in sys.argv
a = [int(x) for x in sys.argv[1:] if x.isdigit()]
seed, n = (a + [20261204, 200][len(a):])
done = {int(m) for m in re.findall(r'^\| (\d+) \| \d+ \| ✅(?! \(پیش از)', (ROOT / 'method/readings/PROGRESS.md').read_text(), re.M)} | {1, 112}
V, pool = I.load(), []
for s in range(1, 115):
    if s in done: continue
    G = I.surah(s, V)
    for (b, w), segs in I.words(s).items():
        if any('PN|' in f for _, _, f in segs) or any('INL|' in f for _, _, f in segs): continue
        g = G[b][w - 1]
        if g['l'] != 'none' and (g['l'] or ALL): pool.append((s, b, w, g))
print(f'# {len(pool)} واژهٔ حکم‌دار؛ {n} نمونه؛ seed {seed}')
for i, (s, b, w, g) in enumerate(sorted(random.Random(seed).sample(pool, n), key=lambda t: t[:3]), 1):
    print(f"{i}. {s}:{b}:{w} {g['a']} = {g['g']} [{g['l']}]\n   {quran(s)[b]}\n   حکم: {g['n'][:260]}")
