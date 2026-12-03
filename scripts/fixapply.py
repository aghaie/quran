"""method/fix/<id>_<start>.tsv (سطر\tقدیم\tجدید) را روی raw/<id>.txt اعمال می‌کند → transcripts/<id>.txt. اجرا: python3 fixapply.py"""
import glob, re
from pathlib import Path
R = Path('youtube/transcripts/raw'); T = Path('youtube/transcripts'); bad = []; n = 0
for p in sorted(R.glob('*.txt')):
    L = p.read_text().split('\n')
    for f in sorted(glob.glob(f'method/fix/{p.stem}_*.tsv')):
        for row in open(f, encoding='utf-8'):
            a = row.rstrip('\n').split('\t')
            if len(a) != 3 or not a[0].isdigit(): continue
            i = int(a[0]) - 1
            if 0 <= i < len(L) and a[1] in L[i]: L[i] = L[i].replace(a[1], a[2]); n += 1
            else: bad.append((p.stem, row.strip()[:80]))
    (T / p.name).write_text('\n'.join(L), encoding='utf-8')
print('اعمال', n, 'ناموفق', len(bad)); [print(*b) for b in bad[:15]]
