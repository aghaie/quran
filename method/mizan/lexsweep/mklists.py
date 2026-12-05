"""فهرست‌های مرحلهٔ ۱ (کامل کردنِ واژه‌نامه): لِم‌های بی‌حکم، گروه‌شده به ریشه، به ترتیبِ نخستین سوره، ~N لِم در هر فهرست.
  python3 method/mizan/lexsweep/mklists.py [N]"""
import sys, collections
from pathlib import Path
sys.path.insert(0, 'scripts'); import swords as S
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50
D = Path('method/mizan/lexsweep')
bl, br = S.verdicts()
miss = [l for l in S.LEM if not S.has(l, bl, br)]
G = collections.defaultdict(list)
for l in miss: G[S.LEM[l]['root'] or '#' + l].append(l)
groups = sorted(G.values(), key=lambda g: min(min(S.LEM[l]['verses']) for l in g))
lists, cur = [], []
for g in groups:
    if cur and len(cur) + len(g) > N: lists.append(cur); cur = []
    cur += g
lists.append(cur)
for i, ls in enumerate(lists):
    out = []
    for l in ls:
        e = S.LEM[l]; r = e['root']
        sib = [f"{k}: {v[0]['label']}: {v[0]['reading'][:70]}" for k in S.LEM if k != l and r and S.LEM[k]['root'] == r and (v := S.has(k, bl, br))][:4]
        out.append(f"{l} (ریشه {r or '-'}؛ {len(e['verses'])} آیه؛ ریشه {len(S.ROOTV[r]) if r else '-'} آیه)" + (f"\n    هم‌ریشهٔ حکم‌دار: " + ' ‖ '.join(sib) if sib else ''))
    (D / f'list-{i:02d}.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
print(len(miss), 'لِم در', len(lists), 'فهرست')
