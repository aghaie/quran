"""اصلاح‌های ردکننده (rev.md) را در ترجمه (tr*.md) می‌نشاند، فقط درونِ سطرِ همان آیه.
  python3 scripts/p2apply.py method/readings/p2/013 [--dry]
rev.md: «آیه | نوع | ایراد | متنِ کنونی | متنِ پیشنهادی» (آیه رقمِ فارسی یا لاتین). skip.txt (اختیاری): شمارهٔ آیه‌هایی که Claude رد کرده، هر سطر یکی.
هر سطری که متنِ کنونی‌اش در سطرِ آیه یکتا نباشد چاپ می‌شود و نوشته نمی‌شود."""
import re, sys
from pathlib import Path
FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
D = Path(sys.argv[1]); dry = '--dry' in sys.argv
skip = set((D / 'skip.txt').read_text().translate(FA).split()) if (D / 'skip.txt').exists() else set()
fixes = []
for l in (D / 'rev.md').read_text().splitlines():
    f = [x.strip() for x in l.split(' | ')]
    if len(f) == 5 and re.fullmatch(r'[0-9۰-۹]+', f[0]): fixes.append((f[0].translate(FA), f[3], f[4]))
for tr in sorted(D.glob('tr*.md')):
    L = tr.read_text().splitlines(); n = 0
    for a, old, new in fixes:
        if a in skip: continue
        idx = [i for i, x in enumerate(L) if re.match(r'\s*>\s*([0-9۰-۹]+)\s', x) and re.match(r'\s*>\s*([0-9۰-۹]+)', x).group(1).translate(FA) == a]
        if not idx: continue
        i = idx[0]
        if L[i].count(old) != 1: print(f'✗ {tr.name} {a}: «{old[:50]}» {L[i].count(old)} بار'); continue
        L[i] = L[i].replace(old, new); n += 1
    if not dry: tr.write_text('\n'.join(L) + '\n')
    print(tr.name, n, 'اصلاح', '(dry)' if dry else '')
