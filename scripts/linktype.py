"""آزمونِ «نوعِ پیوند»: قرآن در برابرِ ۲۰ نمونهٔ بخاری. قاعده‌ها و معنای نتیجه: method/readings/control/PREREG.md

  python3 scripts/linktype.py calib     واسنجی روی یافته‌های README
  python3 scripts/linktype.py run       جدولِ مقایسه + نمونهٔ برخوردها در method/readings/control/hits.md
  python3 scripts/linktype.py test
"""
import collections, functools, itertools, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from compare import matn

R = Path(__file__).resolve().parent.parent
OUT = R / 'method/readings/control'
DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ﻿]')
NEG = {'لا', 'ما', 'لم', 'لن', 'ليس', 'ليسوا', 'ليست', 'غير', 'كلا'}
DEF = {'هو', 'هي', 'هم', 'هما', 'الذي', 'التي', 'الذين', 'ادراك', 'ادريك'}
PART = NEG | DEF
W, GAP, JAC, SEEDS = 3, 20, 0.5, range(1, 21)


def tok(t):
    t = DIAC.sub('', t); t = re.sub('[أإآٱ]', 'ا', t).replace('ة', 'ه').replace('ى', 'ي')
    t = re.sub(r'[^ء-ي\s]', ' ', t)
    out = []
    for w in t.split():
        v = re.sub('^(و|ف)', '', w) if len(w) > 2 else w
        if w in PART: out.append(w); continue
        if v in PART: out.append(v); continue
        out.append(re.sub(r'^(و|ف)?(ب|ل|ك)?(ال)?', '', w) or w)
    return out


content = lambda w: len(w) > 2 and w not in PART


def quran():
    U, ref = [], []
    for l in open(R / 'method/fix/quran.txt', encoding='utf-8'):
        s, a, t = l.rstrip('\n').split('|', 2); U.append(tok(t)); ref.append((int(s), int(a)))
    return U, ref


@functools.lru_cache(None)
def docs(name):
    """سندهای یک متنِ گواه، هر سند فهرستِ واژه‌ها؛ واحدِ بُر زدن: حدیث، فصل، قصیده."""
    if name == 'bukhari':
        return tuple(tuple(tok(matn(h['arabic']))) for h in json.load(open(R / 'method/ext/hadith/bukhari.json'))['hadiths'])
    f = {'bible': 'bible_ar_vandyke', 'poetry': 'poetry_ashaar_classical'}[name]
    return tuple(tuple(w for v in d['verses'] for w in tok(v)) for d in json.load(open(R / f'method/ext/control/{f}.json')))


def cut(D, lens, seed, budget=None):
    """سندها را با بذر بُر بزن، جریان بساز، با طول‌های بُرخوردهٔ آیه ببُر؛ با budget تا سقفِ واژه."""
    H = list(D); rnd = random.Random(seed); rnd.shuffle(H)
    stream = [w for h in H for w in h]
    L = lens[:]; rnd.shuffle(L)
    out, i = [], 0
    for n in L:
        if i + n > len(stream) or (budget and i + n > budget): break
        out.append(list(stream[i:i + n])); i += n
    return out


def bukhari(lens, seed):
    return cut(docs('bukhari'), lens, seed)


def windows(U, B, k=20):
    """k پنجرهٔ پیوستهٔ قرآن، هر کدام تا سقفِ B واژه؛ آغازها یکسان پخش بر [0, s_max]؛ بی دور زدن."""
    tail, smax = 0, 0
    for s in range(len(U) - 1, -1, -1):
        tail += len(U[s])
        if tail >= B: smax = s; break
    out = []
    for j in range(k):
        s = round(j * smax / (k - 1)); e, t = s, 0
        while e < len(U) and t + len(U[e]) <= B: t += len(U[e]); e += 1
        out.append((s, e))
    return out


def near(seq, w, S):
    """آیا نشانه‌ای از S در ±W واژهٔ هر رخدادِ w هست؟"""
    for i, x in enumerate(seq):
        if x == w and any(y in S for y in seq[max(0, i - W):i] + seq[i + 1:i + 1 + W]): return True
    return False


def base_p(U, S):
    hit = n = 0
    for seq in U:
        for i, x in enumerate(seq):
            if content(x):
                n += 1; hit += any(y in S for y in seq[max(0, i - W):i] + seq[i + 1:i + 1 + W])
    return hit / n


def links(U):
    df = collections.defaultdict(set)
    for k, seq in enumerate(U):
        for w in set(seq):
            if content(w): df[w].add(k)
    cs = [{w for w in seq if content(w)} for seq in U]
    out = []
    for w, ks in df.items():
        if 2 <= len(ks) <= 3:
            for a, b in itertools.combinations(sorted(ks), 2):
                if b - a > GAP and len(cs[a] & cs[b]) / len(cs[a] | cs[b]) < JAC: out.append((w, a, b))
    return out


def typed(U, L, S):
    return [(w, a, b) for w, a, b in L if near(U[a], w, S) != near(U[b], w, S)]


def stats(U):
    L = links(U); r = {'n': len(L), 'per1k': 1000 * len(L) / len(U)}
    for k, S in (('R', NEG), ('D', DEF)):
        p = base_p(U, S); obs = len(typed(U, L, S)) / len(L)
        r[k] = obs; r[k + 'lift'] = obs / (2 * p * (1 - p))
    return r


FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')


def calib():
    U, ref = quran(); idx = {r: i for i, r in enumerate(ref)}
    df = collections.Counter(w for seq in U for w in set(seq) if content(w))
    text = (R / 'method/readings/README.md').read_text().translate(FA)
    pairs = set()
    for line in text.splitlines():
        rs = [idx[(int(s), int(a))] for s, a in re.findall(r'(\d{1,3}):(\d{1,3})', line) if (int(s), int(a)) in idx]
        for a, b in itertools.combinations(sorted(set(rs)), 2):
            for w in set(U[a]) & set(U[b]):
                if content(w) and 2 <= df[w] <= 3: pairs.add((w, a, b))
    pairs = sorted(pairs)
    res = {k: len(typed(U, pairs, S)) / len(pairs) for k, S in (('R', NEG), ('D', DEF))}
    print(f'پیوندهای تأییدشده (README، واژهٔ کمیابِ مشترک): {len(pairs)}')
    for k in res: print(f'  {k}: {res[k]:.0%} گرفته شد  →  {"گذشت" if res[k] >= .25 else "بی‌اعتبار (<۲۵٪)"}')
    return res, pairs, U, ref


def run():
    U, ref = quran(); lens = [len(x) for x in U]
    q = stats(U); B = [stats(bukhari(lens, s)) for s in SEEDS]
    rows = ['| سنجه | قرآن | بخاری: کمینه | بخاری: میانه | بخاری: بیشینه | قرآن بیرون از دامنه؟ |', '|---|---|---|---|---|---|']
    for k, f in (('n', '{:.0f}'), ('per1k', '{:.0f}'), ('R', '{:.1%}'), ('Rlift', '{:.2f}'), ('D', '{:.1%}'), ('Dlift', '{:.2f}')):
        v = sorted(b[k] for b in B); out = 'بالاتر' if q[k] > v[-1] else 'پایین‌تر' if q[k] < v[0] else 'نه'
        rows.append(f'| {k} | {f.format(q[k])} | {f.format(v[0])} | {f.format(v[len(v)//2])} | {f.format(v[-1])} | {out} |')
    print('\n'.join(rows))
    hb = bukhari(lens, 1); md = ['# نمونهٔ برخوردهای قاعده‌ها (برای تخمینِ درستیِ قاعده، نه داوری)\n']
    for name, X, rf in (('قرآن', U, ref), ('بخاری (بذر ۱)', hb, None)):
        L = links(X)
        for k, S in (('R', NEG), ('D', DEF)):
            md.append(f'\n## {name} — {k}\n')
            for w, a, b in random.Random(7).sample(typed(X, L, S), 20):
                lab = (lambda i: f'{rf[i][0]}:{rf[i][1]}') if rf else (lambda i: f'#{i}')
                md.append(f'- **{w}** · {lab(a)}: {" ".join(X[a])}\n  · {lab(b)}: {" ".join(X[b])}')
    (OUT / 'hits.md').write_text('\n'.join(md) + '\n')
    return q, B


B2 = 55000


def density():
    """پیش‌ثبتِ دوم (method/readings/control/PREREG-2.md): شمارِ پیوندِ دور با بودجهٔ برابر."""
    U, ref = quran(); lens = [len(x) for x in U]
    # لایهٔ دوم (۷۸٬۲۴۵): وارسیِ بازتولید
    qn = len(links(U))
    T2 = {'bukhari': [], 'bible': []}
    for name in T2:
        for sd in SEEDS:
            X = cut(docs(name), lens, sd); T2[name].append((len(links(X)), len(X), sum(map(len, X))))
    b = sorted(x[0] for x in T2['bukhari'])
    print(f'لایهٔ ۷۸٬۲۴۵ — قرآن {qn}؛ بخاری کمینه/میانه/بیشینه {b[0]}/{b[len(b)//2]}/{b[-1]}')
    assert (qn, b[0], b[len(b)//2], b[-1]) == (3673, 3683, 3879, 4025), 'بازتولیدِ آزمونِ نخست شکست؛ بایست'
    # لایهٔ اصلی (B2)
    T1 = {'quran': []}
    for s, e in windows(U, B2):
        X = U[s:e]; T1['quran'].append((len(links(X)), len(X), sum(map(len, X)), f'{ref[s][0]}:{ref[s][1]}–{ref[e-1][0]}:{ref[e-1][1]}'))
    for name in ('bukhari', 'bible', 'poetry'):
        T1[name] = []
        for sd in SEEDS:
            X = cut(docs(name), lens, sd, B2); T1[name].append((len(links(X)), len(X), sum(map(len, X))))
    return qn, T2, T1


def report(qn, T2, T1):
    md = ['| متن | نمونه | پیوندِ دور: کمینه | میانه | بیشینه | واحد (میانه) | واژه (میانه) | در هر ۱۰۰۰ واحد (میانه) | داوری |', '|---|---|---|---|---|---|---|---|---|']
    q = [x[0] for x in T1['quran']]
    for name, fa in (('quran', 'قرآن (پنجره)'), ('bukhari', 'بخاری'), ('bible', 'کتاب‌مقدس'), ('poetry', 'شعر')):
        T = T1[name]; v = sorted(x[0] for x in T); m = lambda i: sorted(x[i] for x in T)[len(T) // 2]
        per = sorted(1000 * x[0] / x[1] for x in T)[len(T) // 2]
        md.append(f'| {fa} | {len(T)} | {v[0]} | {v[len(v)//2]} | {v[-1]} | {m(1)} | {m(2)} | {per:.0f} | {"—" if name == "quran" else verdict(q, v)} |')
    md.append('')
    md.append('پنجره‌های قرآن: ' + '، '.join(f'{x[3]} ({x[0]})' for x in T1['quran']))
    md.append('')
    for name, fa in (('bukhari', 'بخاری'), ('bible', 'کتاب‌مقدس')):
        v = sorted(x[0] for x in T2[name])
        md.append(f'لایهٔ ۷۸٬۲۴۵ — {fa}: {v[0]} / {v[len(v)//2]} / {v[-1]} (کمینه/میانه/بیشینه)؛ قرآنِ کامل {qn}')
    print('\n'.join(md))


def verdict(q, c):
    lo, hi = min(c), max(c)
    if all(x > hi for x in q): return 'قرآن بالاتر'
    if all(x < lo for x in q): return 'قرآن پایین‌تر'
    return 'هم‌پوشان'


def test():
    assert tok('وَلَا') == ['لا'] and tok('فَلَيْسَ') == ['ليس'] and tok('ٱلَّذِينَ') == ['الذين'] and tok('وَٱلْكِتَٰبِ') == ['كتب']
    assert near(['لا', 'x', 'كتاب'], 'كتاب', NEG) and not near(['كتاب', 'a', 'b', 'c', 'لا'], 'كتاب', NEG)
    U = [['كتاب', 'لا']] + [['z%d' % i] for i in range(25)] + [['كتاب', 'نور', 'سماء']]
    assert links(U) == [('كتاب', 0, 26)] and typed(U, links(U), NEG) == [('كتاب', 0, 26)]
    W = windows([['a'] * 3] * 10, 7)
    assert all(e - s == 2 and e <= 10 for s, e in W) and W[0][0] == 0 and W[-1][0] == 7, W
    D = (('a', 'b'), ('c',), ('d', 'e', 'f'))
    assert cut(D, [1, 2, 3], 5) == cut(D, [1, 2, 3], 5) and sum(map(len, cut(D, [1, 1, 1, 1, 1, 1], 3, 4))) <= 4
    print('ok')


if __name__ == '__main__':
    {'calib': calib, 'run': run, 'test': test, 'density': lambda: report(*density())}[sys.argv[1] if sys.argv[1:] else 'test']()
