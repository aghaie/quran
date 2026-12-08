"""چکیدهٔ سوره‌های مرحلهٔ ۲ از موجِ ۳ (p2/NNN/readme.md، فقط سوره‌هایی که NNN.md دارند) را میانِ دو نشانه در README می‌گذارد.
  python3 scripts/p2readme.py   (دوباره‌اجراشدنی)"""
import glob, re
from pathlib import Path
D = Path('method/readings'); R = D / 'README.md'
A, B = '<!-- p2-w3:start -->', '<!-- p2-w3:end -->'
parts = []
for f in sorted(glob.glob(str(D / 'p2/[0-9][0-9][0-9]/readme.md'))):
    n = f.split('/')[-2]
    if int(n) >= 21 and (D / f'{n}.md').exists() and int(n) not in (24, 70) and int(n) < 98:
        parts.append(Path(f).read_text().strip())
t = R.read_text()
block = A + '\n' + '\n\n'.join(parts) + '\n' + B
if A in t: t = re.sub(re.escape(A) + r'.*?' + re.escape(B), lambda m: block, t, flags=re.S)
else:
    i = t.index('## قرائتِ ۱ تا ۱۱۴')
    t = t[:i] + block + '\n\n' + t[i:]
R.write_text(t); print(len(parts), 'سوره')
