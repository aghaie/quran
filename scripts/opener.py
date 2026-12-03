"""آزمونِ P20: آیا آیهٔ نخستِ هر روایت بیش از آیه‌های دیگرش ریشه‌های ویژهٔ همان روایت را دارد؟
  python3 scripts/opener.py        جدول و خلاصه (معیار در method/mizan/p20-prereg.md)
  python3 scripts/opener.py test   خودآزمایی"""
import re, sys
from dossier import load_morph

S = {  # پیامبر -> [(سوره, از, تا)] ؛ عیناً از p20-prereg.md
    'نوح': [(7, 59, 64), (11, 25, 49), (26, 105, 122), (54, 9, 17)],
    'هود': [(7, 65, 72), (11, 50, 60), (26, 123, 140), (54, 18, 22)],
    'صالح': [(7, 73, 79), (11, 61, 68), (26, 141, 159), (54, 23, 32)],
    'لوط': [(7, 80, 84), (11, 77, 83), (26, 160, 175), (54, 33, 40)],
    'شعیب': [(7, 85, 93), (11, 84, 95), (26, 176, 191)],
}

def roots(W, s, a):
    return {m.group(1) for _, _, p, f in W[(s, a)] if p in 'NV' for m in [re.search(r'ROOT:([^|]+)', f)] if m}

def pct(scores, i):
    x, rest = scores[i], scores[:i] + scores[i + 1:]
    return (sum(y < x for y in rest) + 0.5 * sum(y == x for y in rest)) / len(rest)

def score_story(R):
    """R: فهرستِ روایت‌ها، هر کدام فهرستِ مجموعه‌ریشهٔ آیه‌ها. خروجی: امتیازِ هر آیه (leave-one-out)."""
    out = []
    for i, rv in enumerate(R):
        others = set().union(*(r for j, rr in enumerate(R) if j != i for r in rr))
        sc = []
        for k, ra in enumerate(rv):
            rest = set().union(*(r for kk, r in enumerate(rv) if kk != k))
            sc.append(len(ra & (rest - others)) / len(ra) if ra else 0.0)
        out.append(sc)
    return out

def main():
    W = load_morph()
    rows = []
    for p, spans in S.items():
        R = [[roots(W, s, a) for a in range(x, y + 1)] for s, x, y in spans]
        for (s, x, y), sc in zip(spans, score_story(R)):
            rows.append((p, f'{s}:{x}–{y}', len(sc), sc[0], pct(sc, 0), sc[-1], pct(sc, len(sc) - 1)))
    print('| پیامبر | روایت | n | امتیاز نخست | صدک نخست | امتیاز پایانی | صدک پایانی |\n|---|---|---|---|---|---|---|')
    for r in rows:
        print('| %s | %s | %d | %.2f | %.2f | %.2f | %.2f |' % r)
    f, l = [r[4] for r in rows], [r[6] for r in rows]
    print(f'\nمیانگین صدک نخست {sum(f)/len(f):.3f} · پایانی {sum(l)/len(l):.3f} · نخست بالای ۰٫۵: {sum(v > .5 for v in f)} از {len(f)} · پایانی بالای ۰٫۵: {sum(v > .5 for v in l)}')

def test():
    # روایتِ ۰: آیهٔ نخست ریشهٔ ویژهٔ «ب» را دارد که در آیهٔ دیگرِ همین روایت هم هست
    R = [[{'ا', 'ب'}, {'ب', 'ج'}, {'ا'}], [{'ا'}, {'ج'}]]
    sc = score_story(R)
    assert sc[0] == [0.5, 0.5, 0.0], sc[0]       # ج در روایتِ دیگر هست پس ویژه نیست
    assert sc[1] == [0.0, 0.0]
    assert pct([1, 0, 0], 0) == 1.0 and pct([0, 0, 1], 0) == 0.25
    print('ok')

if __name__ == '__main__':
    test() if sys.argv[1:] == ['test'] else main()
