"""فهرست‌های گواهِ جفری: لِم‌های سرواژهٔ بدره‌ای/جفری که ردیفِ «بیرون از قرآن»شان جفری ندارد، ضعیف‌ترین برچسب اول.
  python3 method/mizan/extsweep/mkjeff.py [N] [FIRST] [--write]
list-16..18 (۱۸ آذر) ناشناخته/ظن ضعیف بود؛ list-19.. بقیه (ظن، ظن قوی، علم) و سرواژه‌های بی‌مدخلِ انگلیسی (فقط متنِ بدره‌ای)."""
import sys
from pathlib import Path
sys.path.insert(0, 'scripts'); import swords as S, badjoin as J
a = [x for x in sys.argv[1:] if not x.startswith('--')]
N = int(a[0]) if a else 40
FIRST = int(a[1]) if len(a) > 1 else 19
D = Path('method/mizan/extsweep')
bl, br = S.verdicts()
items = []
for e in J.B:
    b, lab, ext = J.row(e)
    if b == 'جفری‌دار': continue
    kind = ('افزودن' if ext else 'تازه') + ('' if e.get('jline') else '؛ بی‌مدخلِ انگلیسی: فقط متنِ بدره‌ای')
    lem = S.nf(e['lem'])
    L = S.LEM.get(lem, {'root': e['root'], 'verses': set()})
    vs = S.has(lem, bl, br) if lem in S.LEM else []
    q = vs[0]['reading'] if vs else '-'
    s = (f"{lem} (ریشه {L['root'] or '-'}؛ {len(L['verses'])} آیه؛ {', '.join(f'{x}:{y}' for x, y in sorted(L['verses'])[:4])})  [{kind}؛ حکمِ قرآنی: {lab}]\n"
         f"    قرآن: {q[:160]}\n"
         f"    جفری: python3 scripts/ajami.py {lem}   (بدره‌ای: «## صفحهٔ pdf {e['page']}» در method/ext/lugha/badrei.txt؛ {e['ar']} {e['latin']})")
    for x in ext: s += f"\n    ردیفِ کنونیِ بیرون از قرآن: {x['reading'][:400]}"
    items.append((J.RANK.get(lab, 9), s))
items.sort(key=lambda x: x[0])
if '--write' in sys.argv:
    for i in range(0, len(items), N):
        (D / f'list-{FIRST + i // N}.txt').write_text('\n'.join(s for _, s in items[i:i + N]) + '\n', encoding='utf-8')
print(len(items), 'لِم؛', (len(items) + N - 1) // N, 'فهرست از', FIRST)
