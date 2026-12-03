"""شانس: «این دو فقط k بار با هم آمده‌اند» چقدر ویژه است؟ دو سنجهٔ جدا، که نباید با هم اشتباه شوند:
  python3 scripts/chance.py pair غضب ضلل [N]   یک یافته: k، «بُر» و «عادی»  (ریشه یا لِمِ QAC با اعراب؛ «عادی» همیشه از جفت‌ریشه‌هاست و برای لِم تقریبی است)
  python3 scripts/chance.py sura 1 [N]         همهٔ جفت‌ریشه‌های هم‌آیه در سوره (کمیاب‌تر ≤۳۰ آیه) که جای دیگر هم با هم آمده‌اند، با «عادی»
  python3 scripts/chance.py shuffle [دور]      کلِ قرآن: شمارِ جفت‌های ≥۲ بار هم‌نشین، واقعی در برابرِ بُرخورده
  python3 scripts/chance.py test
N = پنجرهٔ ±N آیه در یک سوره (پیش‌فرض ۰ = همان آیه)، مثلِ `swords.py near`. شمار = آیه‌های ریشهٔ کمیاب‌تر که دیگری در پنجره‌اش هست.

۱. «بُر» (تصادفِ محض، به شرطِ یک هم‌نشینی): جفت را از آیه‌ای برداشته‌ایم که خودش یک هم‌نشینی است؛ پس آن یکی داده است.
   بقیهٔ آیه‌های دو واژه را تصادفی می‌نشانیم (بسامد ثابت، آیهٔ بلندتر محتمل‌تر) و می‌پرسیم در چند درصدِ دفعات دست‌کم
   k−۱ بار **دیگر** هم‌نشین می‌شوند. (بی این شرط، عدد حدودِ ۵۰ برابر کوچک‌تر و گمراه‌کننده است: نفر+حذر ۰.۰۰۲ به جای ۰.۰۷.)
   کوچک بودنش فقط می‌گوید «این دو واژه بی‌ربط نیستند»؛ هم‌موضوع بودن و تعبیرِ جاافتاده هم همین را می‌سازد.
   در پنجرهٔ N>۰ بُر ترتیبِ آیه‌ها را هم به هم می‌زند. اگر جفت را نه از یک آیه بلکه از پیش برگزیده‌ای، `perm_p` بی‌شرط را بخوان.
۲. «عادی» (رتبه میانِ همانندها، نه احتمالِ تصادف): از جفت‌ریشه‌های قرآن با همان ردهٔ بسامد (۱، ۲–۳، ۴–۷، ۸–۱۵، …)
   که دست‌کم یک بار با هم آمده‌اند، چه سهمی دست‌کم k بار با هم آمده‌اند (هر جفت با وزنِ شمارِ هم‌نشینی‌اش، چون جفت را
   از یک آیه یافته‌ایم). برای k=۱ همیشه ۱ است و برای k=۲ تقریباً فقط به ردهٔ بسامد بسته است؛ یعنی «دو بار با هم» به‌خودیِ‌خود
   جفت را از هزاران جفتِ دیگر جدا نمی‌کند.
خوانش: بُرِ کوچک + عادیِ بزرگ = پیوند واقعی است ولی از جنسِ پیوندهای فراوانِ قرآن (هم‌موضوعی)؛ شمار به‌تنهایی آن را
یافتهٔ ویژه نمی‌کند. این ابزار فقط بسامد را می‌سنجد؛ معنای پیوند هنوز با میزان داوری می‌شود."""
import collections, random, sys
from swords import ROOTV, verses_of

CAP = 200  # ponytail: ریشه‌های بالای ۲۰۰ آیه بیرون از «عادی» و shuffle (حافظه)؛ اگر یافته‌ای بر آن‌ها بنا شد، سقف را بالا ببر
RARE = 30  # همان «کمیاب» در swords.py
B = lambda n: n.bit_length()
key = lambda na, nb: (min(B(na), B(nb)), max(B(na), B(nb)))
FREQ = {r: len(v) for r, v in ROOTV.items()}
rk = lambda r: (FREQ[r], r)

def by_verse(cap=CAP):
    V = collections.defaultdict(set)
    for r, vs in ROOTV.items():
        if FREQ[r] <= cap:
            for v in vs: V[v].add(r)
    return V

def counts(n, V):
    """(ریشهٔ کمیاب‌تر، دیگری) → شمارِ آیه‌های ریشهٔ کمیاب‌تر که دیگری در ±n آن است."""
    C = collections.Counter()
    for (s, a), rs in V.items():
        win = set().union(*(V.get((s, a + d), ()) for d in range(-n, n + 1)))
        for x in rs:
            for y in win:
                if x != y and rk(x) < rk(y): C[(x, y)] += 1
    return C

def base(C):
    H = collections.defaultdict(collections.Counter)  # ردهٔ بسامد → شمار → چند جفت
    for (x, y), k in C.items(): H[key(FREQ[x], FREQ[y])][k] += 1
    def p(na, nb, k):
        h = H.get(key(na, nb))
        if not h: return None
        return sum(kk * c for kk, c in h.items() if kk >= k) / sum(kk * c for kk, c in h.items())
    return p

def co(A, B_, n):
    if len(B_) < len(A): A, B_ = B_, A
    return sorted(v for v in A if any((v[0], v[1] + d) in B_ for d in range(-n, n + 1)))

def perm_p(na, nb, k, n, rounds=2000, rng=None):
    """سهمِ دفعاتی که دو مجموعهٔ تصادفیِ آیه (به اندازهٔ na و nb، آیهٔ بلندتر محتمل‌تر) دست‌کم k بار هم‌نشین می‌شوند."""
    rng = rng or random.Random(0); V = by_verse(10**9); vs = list(V); w = [len(V[v]) for v in vs]
    def draw(m):
        out = set()
        while len(out) < m: out.update(rng.choices(vs, w, k=m - len(out)))
        return out
    return sum(len(co(draw(na), draw(nb), n)) >= k for _ in range(rounds)) / rounds

def pair(a, b, n=0):
    A, Bv = verses_of(a), verses_of(b); ks = co(A, Bv, n)
    t = base(counts(n, by_verse()))(len(A), len(Bv), len(ks)); pp = perm_p(len(A) - 1, len(Bv) - 1, len(ks) - 1, n) if ks else 1.0
    print(f'# «{a}» ({len(A)} آیه) با «{b}» ({len(Bv)} آیه)، ±{n}: k = {len(ks)} ({"، ".join(f"{x}:{y}" for x, y in ks)})')
    print(f'بُر (تصادف، به شرطِ یک هم‌نشینی) = {pp:.3f} · عادی (سهمِ جفت‌های هم‌بسامدِ هم‌نشین با ≥k) = ' + (f'{t:.2f}' if t is not None else 'ندارد'),
          '' if max(len(A), len(Bv)) <= CAP else f'· هشدار: واژهٔ بالای {CAP} آیه؛ «عادی» تقریبی است')
    return len(ks), pp, t

def sura(s, n=0):
    V = by_verse(); C = counts(n, V); p = base(C)
    rare = {r for (ss, _), rs in V.items() if ss == s for r in rs if FREQ[r] <= RARE}
    sv = {r for (ss, _), rs in V.items() if ss == s for r in rs}
    tested = {(x, y) for (x, y), k in C.items() if x in rare and y in sv  # x کمیاب‌تر است؛ همنشینش هر بسامدی تا سقف
              and any(v[0] == s for v in co(ROOTV[x], ROOTV[y], n))}
    rows = sorted(((p(FREQ[x], FREQ[y], C[(x, y)]), x, y) for x, y in tested if C[(x, y)] >= 2))
    print(f'# سورهٔ {s}، ±{n}: {len(tested)} جفتِ هم‌نشین (کمیاب‌تر ≤{RARE} آیه) · {len(rows)} جای دیگر هم با هم آمده‌اند ({100*len(rows)//max(1,len(tested))}٪)')
    print('| جفت | آیهٔ هر یک | k | عادی | آیه‌ها |\n|---|---|---|---|---|')
    for pv, x, y in rows:
        print(f'| {x} + {y} | {FREQ[x]}/{FREQ[y]} | {C[(x, y)]} | {pv:.2f} | {"، ".join(f"{a}:{b}" for a, b in co(ROOTV[x], ROOTV[y], n))} |')

def multi(C): return sum(1 for (x, _), k in C.items() if k >= 2 and FREQ[x] <= RARE), sum(1 for (x, _) in C if FREQ[x] <= RARE)

def shuffle(rounds=20, seed=0):
    """ریشه‌ها را میانِ آیه‌ها بُر می‌زند (بسامدِ هر ریشه و شمارِ جای هر آیه ثابت؛ تکراریِ درونِ یک آیه یکی می‌شود)."""
    V = by_verse(); real = multi(counts(0, V)); rng = random.Random(seed)
    slots = [v for v, rs in V.items() for _ in rs]; roots = [r for rs in V.values() for r in rs]; sim = []
    for _ in range(rounds):
        rng.shuffle(roots); S = collections.defaultdict(set)
        for v, r in zip(slots, roots): S[v].add(r)
        sim.append(multi(counts(0, S)))
    m2 = sum(a for a, _ in sim) / rounds; m1 = sum(b for _, b in sim) / rounds
    print(f'# جفت‌ریشه‌های هم‌آیه (کمیاب‌تر ≤{RARE} آیه، هر دو ≤{CAP}):')
    print(f'واقعی: {real[1]} جفت، {real[0]} تا ≥۲ بار ({100*real[0]/real[1]:.1f}٪) · بُرخورده ({rounds} دور): {m1:.0f} جفت، {m2:.0f} تا ≥۲ بار ({100*m2/m1:.1f}٪)'
          f' · نسبتِ ≥۲ بار: {real[0]/m2:.1f} برابرِ تصادف')
    return real, (m1, m2)

def test():
    k, pp, t = pair('غضب', 'ضلل')
    assert k == 2 and .3 < pp < .8 and 0 < t < 1      # «فقط دو بار» با واژهٔ پرتکرار: تصادف
    assert pair('طفأ', 'نور')[1] < .02               # هر ۳ آیهٔ طفأ با نور: بیرون از تصادف
    C = counts(0, by_verse()); x, y = sorted(['غضب', 'ضلل'], key=rk)
    assert C[(x, y)] == 2 and C[(y, x)] == 0           # بی‌جهت، یک بار شمرده
    assert counts(2, by_verse())[(x, y)] >= 2           # پنجره کم نمی‌کند
    assert perm_p(5, 5, 0, 0, 50) == 1 and perm_p(1, 1, 1, 0, 300) < .05   # k=۰ همیشه؛ دو تک‌آیه تقریباً هرگز
    real, (m1, m2) = shuffle(3)
    assert real[0] > m2                                  # قرآن از بُرخورده خوشه‌ای‌تر است
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == 'pair': pair(a[1], a[2], int(a[3]) if len(a) > 3 else 0)
    elif a[0] == 'sura': sura(int(a[1]), int(a[2]) if len(a) > 2 else 0)
    elif a[0] == 'shuffle': shuffle(int(a[1]) if len(a) > 1 else 20)
    elif a[0] == 'test': test()
