"""گزارشِ سوره در مرحلهٔ ۲ را سرهم می‌کند: p2/NNN/head.md + بخش‌های ترجمهٔ tr*.md (شمارهٔ بخش پی‌درپی) + پیوست.
  cd method/readings && python3 ../../scripts/p2assemble.py 016 "<متنِ پیوست>"  → NNN.md"""
import re, sys
from pathlib import Path
n, extra = sys.argv[1], sys.argv[2]
D = Path('p2') / n
fs = sorted(D.glob('tr*.md'), key=lambda p: int(re.sub(r'\D', '', p.stem) or 1))
body, k = [], 0
for f in fs:
    t = f.read_text().split('## ترجمه', 1)[1].split('\n## ', 1)[0]
    for l in t.strip('\n').splitlines():
        m = re.match(r'#### بخشِ \d+ ', l)
        if m: k += 1; l = f'#### بخشِ {k} ' + l[m.end():]
        body.append(l)
out = D.joinpath('head.md').read_text().rstrip() + '\n\n## ۴. ترجمه (از واژه‌نامه)\nپیش‌نویسِ agent، ردکنندهٔ جدا، خواندهٔ Claude. واژهٔ ناشناخته با نامِ عربی‌اش آمده است.\n\n' + '\n'.join(body).strip() + '\n\n## ۵. پیوست\n' + extra + '\n'
Path(f'{n}.md').write_text(out); print(n, k, 'بخش', sum(1 for l in body if l.startswith('> ')), 'آیه')
