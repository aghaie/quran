"""فهرست‌های گواهِ بیرونی: لِم‌هایی که فقط حکمِ «ناشناخته» دارند، گروه‌شده به ریشه، ~N لِم در هر فهرست.
  python3 method/mizan/extsweep/mklists.py [N]   (بازنویسیِ list-*.txt؛ فقط یک بار)"""
import sys, collections
from pathlib import Path
sys.path.insert(0, 'scripts'); import swords as S
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50
D = Path('method/mizan/extsweep')
bl, br = S.verdicts()
unk = [l for l in S.LEM if (vs := S.has(l, bl, br)) and all(v['label'] == 'ناشناخته' for v in vs)]
G = collections.defaultdict(list)
for l in unk: G[S.LEM[l]['root'] or '#' + l].append(l)
groups = sorted(G.values(), key=lambda g: min(min(S.LEM[l]['verses']) for l in g))
lists, cur = [], []
for g in groups:
    if cur and len(cur) + len(g) > N: lists.append(cur); cur = []
    cur += g
lists.append(cur)
for i, ls in enumerate(lists):
    out = []
    for l in ls:
        e = S.LEM[l]; v = S.has(l, bl, br)[0]
        out.append(f"{l} (ریشه {e['root'] or '-'}؛ {len(e['verses'])} آیه؛ {', '.join(f'{s}:{a}' for s, a in sorted(e['verses'])[:4])})\n    قرآن: {v['reading'][:160]}")
    (D / f'list-{i:02d}.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
print(len(unk), 'لِم در', len(lists), 'فهرست')
