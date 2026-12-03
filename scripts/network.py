"""شبکهٔ قرآن: پیوندِ آیه‌ها با واژه‌ها و عبارت‌های کمیابِ مشترک (P24/P25 استاد، کامل و بی‌گزینش).

  python3 scripts/network.py build          ساختن → method/net/edges.tsv و nodes.tsv
  python3 scripts/network.py show 70:19     پیوندهای یک آیه، به ترتیبِ وزن
  python3 scripts/network.py null           خط پایهٔ تصادفی (چند پیوند به این قوت از تصادف می‌آید؟)
  python3 scripts/network.py test           خودآزمایی

واحد = lemma از صرفِ QAC (حرف‌های اضافه و ضمیرها کنار، چون رایج‌اند).
وزنِ یک واژه = log(N / df)، که df شمارِ آیه‌هایی است که واژه در آن‌ها آمده. فقط واژه‌هایی که df ≤ MAXDF دارند پیوند می‌سازند.
وزنِ پیوندِ دو آیه = جمعِ وزنِ واژه‌های کمیابِ مشترک + پاداشِ عبارت (n-gramِ پیاپیِ مشترک با طول ≥ ۲ از lemmaها).
"""
import collections, math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from dossier import load_morph, load_quran

R = Path(__file__).resolve().parent.parent
OUT = R / 'method/net'
MAXDF = 12        # واژه‌ای که در بیش از ۱۲ آیه آمده «رایج» است (P25)
SKIP_POS = {'P'}  # حرف‌ها
SKIP_TAG = ('PRON', 'DEM', 'REL', 'NEG', 'CONJ')


def units(W):
    """آیه -> فهرستِ lemmaها به ترتیب (بی حرف و ضمیر)."""
    U = {}
    for k, segs in W.items():
        seq = []
        for w, form, p, f in segs:
            if p in SKIP_POS or f.startswith(SKIP_TAG): continue
            m = re.search(r'LEM:([^|]+)', f)
            if m: seq.append(m.group(1))
        U[k] = seq
    return U


def ngrams(seq, n):
    return {tuple(seq[i:i + n]) for i in range(len(seq) - n + 1)}


def build_edges(U, maxdf=MAXDF):
    N = len(U)
    df = collections.Counter(l for seq in U.values() for l in set(seq))
    idf = {l: math.log(N / c) for l, c in df.items()}
    rare = {l for l, c in df.items() if 2 <= c <= maxdf}
    inv = collections.defaultdict(set)
    for k, seq in U.items():
        for l in set(seq) & rare: inv[l].add(k)
    E = collections.defaultdict(lambda: [0.0, set(), 0])
    for l, ks in inv.items():
        ks = sorted(ks)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                e = E[(a, b)]; e[0] += idf[l]; e[1].add(l)
    # عبارتِ کمیاب (≥۳ lemmaی پیاپی، در حداکثر MAXDF آیه) خودش پیوند است، حتی اگر واژه‌هایش رایج باشند
    # («تکرارِ عینِ عبارت» استاد، P24). مثال: ۷۰:۳۱ = ۲۳:۷ «فمن ابتغى وراء ذلك…».
    gram = collections.defaultdict(set)
    for k, seq in U.items():
        for g in ngrams(seq, 3): gram[g].add(k)
    for g, ks in gram.items():
        if 2 <= len(ks) <= maxdf:
            ks = sorted(ks)
            for i, a in enumerate(ks):
                for b in ks[i + 1:]: E[(a, b)]
    # پاداشِ عبارت: بلندترین n-gramِ مشترکِ پیاپی (≥۲)
    for (a, b), e in E.items():
        best, shared = 0, set()
        for n in range(2, min(len(U[a]), len(U[b])) + 1):
            common = ngrams(U[a], n) & ngrams(U[b], n)
            if not common: break
            best, shared = n, common
        e[2] = best
        if best >= 2:
            # وزنِ عبارت = کمیابیِ خودِ عبارت (نه واژه‌هایش)، به اضافهٔ طول
            dfg = len(gram.get(next(iter(shared))[:3], ())) if best >= 3 else maxdf
            e[0] += (best - 1) * 1.5 + (math.log(N / max(dfg, 1)) if best >= 3 else 0)
    return E, idf, df


def save(E, U, Q):
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'edges.tsv', 'w') as f:
        f.write('a\tb\tweight\tphrase_len\tshared_lemmas\n')
        for (a, b), (w, ls, ph) in sorted(E.items(), key=lambda x: -x[1][0]):
            f.write(f'{a[0]}:{a[1]}\t{b[0]}:{b[1]}\t{w:.2f}\t{ph}\t{" ".join(sorted(ls))}\n')
    deg = collections.Counter()
    for (a, b), e in E.items(): deg[a] += e[0]; deg[b] += e[0]
    with open(OUT / 'nodes.tsv', 'w') as f:
        f.write('ayah\tstrength\tn_lemmas\ttext\n')
        for k in sorted(U):
            f.write(f'{k[0]}:{k[1]}\t{deg[k]:.1f}\t{len(U[k])}\t{Q[k][:80]}\n')


def null_model(U, seeds=5, maxdf=MAXDF):
    """واژه‌ها را میانِ آیه‌ها جابه‌جا کن (طولِ هر آیه و بسامدِ هر واژه ثابت می‌ماند) و ببین چند پیوند به هر قوت می‌آید."""
    pool = [l for seq in U.values() for l in seq]
    keys = list(U)
    res = []
    for s in range(seeds):
        random.seed(1202 + s); random.shuffle(pool)
        V, i = {}, 0
        for k in keys:
            n = len(U[k]); V[k] = pool[i:i + n]; i += n
        E, _, _ = build_edges(V, maxdf)
        res.append(sorted((e[0] for e in E.values()), reverse=True))
    return res


def test():
    U = {(1, 1): ['ا', 'ب', 'ج', 'د'], (1, 2): ['ا', 'ب', 'ج', 'ه'], (1, 3): ['و', 'ز'], (1, 4): ['و', 'ح']}
    for i in range(5, 40): U[(1, i)] = ['ا']  # «ا» رایج می‌شود
    E, idf, df = build_edges(U, maxdf=3)
    e = E[((1, 1), (1, 2))]
    assert e[1] == {'ب', 'ج'} and e[2] == 3, e          # «ا» رایج است و شمرده نمی‌شود؛ عبارتِ ا ب ج طول ۳
    assert ((1, 3), (1, 4)) in E and E[((1, 3), (1, 4))][2] == 0   # یک واژهٔ مشترک، بی عبارت
    assert ((1, 5), (1, 6)) not in E
    # عبارتِ سه‌واژه‌ایِ رایج‌واژه ولی کمیاب‌عبارت، پیوند می‌سازد
    U2 = {(2, 1): ['س', 'ع', 'ف', 'x'], (2, 2): ['y', 'س', 'ع', 'ف']}
    for i in range(3, 40): U2[(2, i)] = ['س', 'ع', 'ف'][i % 3:i % 3 + 1]  # هر واژه رایج
    E2, _, _ = build_edges(U2, maxdf=3)
    assert ((2, 1), (2, 2)) in E2 and E2[((2, 1), (2, 2))][2] == 3, E2.get(((2, 1), (2, 2)))
    print('ok')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if cmd == 'test': return test()
    W, Q = load_morph(), load_quran()
    U = units(W)
    if cmd == 'build':
        E, idf, df = build_edges(U)
        save(E, U, Q)
        ws = sorted((e[0] for e in E.values()), reverse=True)
        print(f'{len(U)} آیه · {len(E)} پیوند · واژه‌های کمیاب (۲ تا {MAXDF} آیه): {sum(1 for c in df.values() if 2 <= c <= MAXDF)}')
        for t in (10, 15, 20, 30): print(f'  وزن ≥ {t}: {sum(w >= t for w in ws)}')
    elif cmd == 'show':
        s, a = map(int, sys.argv[2].split(':'))
        rows = [l.rstrip('\n').split('\t') for l in open(OUT / 'edges.tsv')][1:]
        me = f'{s}:{a}'
        hits = [r for r in rows if me in (r[0], r[1])][:int(sys.argv[3]) if len(sys.argv) > 3 else 15]
        print(Q[(s, a)])
        for r in hits:
            o = r[1] if r[0] == me else r[0]; os_, oa = map(int, o.split(':'))
            print(f'  {o:8} وزن {r[2]:>6} عبارت {r[3]}  [{r[4]}]  {Q[(os_, oa)][:90]}')
    elif cmd == 'null':
        real = sorted((e[0] for e in build_edges(U)[0].values()), reverse=True)
        nulls = null_model(U)
        print('آستانه\tواقعی\tتصادفی (میانگینِ ۵ بار)\tنسبت')
        for t in (8, 10, 12, 15, 20, 25, 30):
            r = sum(w >= t for w in real); n = sum(sum(w >= t for w in x) for x in nulls) / len(nulls)
            print(f'{t}\t{r}\t{n:.1f}\t{r / n if n else float("inf"):.1f}')


if __name__ == '__main__':
    main()
