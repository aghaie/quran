"""کدام واژه‌های یک سوره حکمِ عامِ ظن/ظن ضعیف/ناشناخته دارند و ترجمه‌شان برچسب می‌خواهد.
python3 scripts/tagaudit.py 8   → برای هر آیه: ترجمهٔ فعلی (با برچسب‌هایش) و لِم‌های کم‌پشتوانه
حکمِ خاصی که این آیه را در گواهش دارد و برچسبش بالاتر است، بر حکمِ عام می‌چربد.
"""
import collections, re, sys
sys.path.insert(0, 'scripts')
import swords as S
from colorpage import verses, quran, fa

RANK = {'علم': 4, 'ظن قوی': 3, 'ظن': 2, 'ظن ضعیف': 1, 'ناشناخته': 0}
s = int(sys.argv[1])
by_lem, by_root = S.verdicts()
spec = collections.defaultdict(list)  # (lem, 's:a') -> برچسب‌های خاص
for l in open(S.M / 'mizan/verdicts.jsonl', encoding='utf-8'):
    v = S.json.loads(l)
    if v.get('scope') == 'خاص' and v['by'] == 'میزان' and v['label'] in RANK:
        for x in v['lem']:
            for e in v['evidence']:
                spec[(S.nf(x), e)].append(v['label'])
q = quran(s)
tr = verses(s, len(q))
low_total = 0
for a in sorted(q):
    low = []
    for lem in S.SV[(s, a)]:
        vs = S.has(lem, by_lem, by_root)
        if not vs:
            continue
        best = max(vs, key=lambda v: RANK.get(v['label'], -1))  # ponytail: چند حکمِ عام → بالاترین؛ اگر یکی کهنه است باید scope=کهنه گرفته باشد
        r = RANK.get(best['label'], -1)
        sp = [RANK[x] for x in spec.get((lem, f'{s}:{a}'), [])]
        if 0 <= r <= 2 and not (sp and max(sp) > r):
            low.append(f"{lem} ({best['label']}: {best['reading'][:70]})")
    if low:
        low_total += len(low)
        print(f'## {s}:{a}\n{q[a]}\n> {tr.get(a, "—")}')
        print('\n'.join('  - ' + x for x in low) + '\n')
print(f'# {low_total} لِمِ کم‌پشتوانه در {len(q)} آیه', file=sys.stderr)
